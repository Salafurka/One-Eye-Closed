# -*- coding: utf-8 -*-
"""GLB optimization core utilities

Portable Windows batch frontend for the official meshoptimizer gltfpack binary.
Only native Python stdlib. Never modifies any source GLB.

Principles:
  - geometry reduction with attribute-aware simplification
  - no -tc, -tw, -ts / other texture resampling or recompression
  - maximum float precision for positions, UVs and normals
  - verify source vs output embedded texture payload SHA-256
  - reject files that do not retain every distinct source texture byte-for-byte
  - one process/file, so batch memory is released between GLBs
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
import zipfile

APP_DIR = Path(__file__).resolve().parent
ENGINE_DIR = APP_DIR / "tools"
ENGINE_PATH = ENGINE_DIR / "gltfpack.exe"
VERSION = '2.0'
ENGINE_TAG = 'v1.2'  # deterministic, tested flag set in the v1.2 documentation
RELEASE_API = f'https://api.github.com/repos/zeux/meshoptimizer/releases/tags/{ENGINE_TAG}'
RELEASE_PAGE = 'https://github.com/zeux/meshoptimizer/releases'
READ_CHUNK = 1024 * 1024
GLB_MAGIC = b'glTF'
JSON_TAG = b'JSON'
BIN_TAG = b'BIN\x00'


class GlbError(RuntimeError):
    pass


def fmt_bytes(n: int) -> str:
    return f'{n / (1024 * 1024):,.1f} MiB'.replace(',', ' ')


def print_flush(*args):
    print(*args, flush=True)


def read_glb_index(path: Path) -> dict:
    """Read only GLB header/JSON chunk; don't read giant BIN or images into memory."""
    with path.open('rb') as f:
        header = f.read(12)
        if len(header) != 12:
            raise GlbError('File too short (missing GLB header)')
        magic, version, length = struct.unpack('<4sII', header)
        if magic != GLB_MAGIC or version != 2:
            raise GlbError('Not a binary glTF 2.0 (.glb)')
        actual = path.stat().st_size
        if actual != length:
            raise GlbError(f'GLB length mismatch, header={length}, file={actual}')
        chunk = f.read(8)
        if len(chunk) != 8:
            raise GlbError('Missing GLB JSON chunk')
        json_len, chunk_type = struct.unpack('<I4s', chunk)
        if chunk_type != JSON_TAG:
            raise GlbError('First chunk is not JSON')
        # Typical GLB JSON is small. Avoid memory blowup on corrupt inputs.
        if json_len > 384 * 1024 * 1024:
            raise GlbError('GLB JSON is implausibly large')
        raw_json = f.read(json_len)
        if len(raw_json) != json_len:
            raise GlbError('Incomplete JSON chunk')
        try:
            data = json.loads(raw_json.decode('utf-8').rstrip(' \x00\r\n\t'))
        except Exception as exc:
            raise GlbError(f'Invalid glTF JSON: {exc}') from exc
        bin_off = 20 + json_len
        f.seek(bin_off)
        more = f.read(8)
        if more:
            if len(more) != 8:
                raise GlbError('Incomplete BIN chunk header')
            bin_len, bin_tag = struct.unpack('<I4s', more)
            if bin_tag != BIN_TAG:
                raise GlbError(f'Unexpected chunk after JSON: {bin_tag!r}')
            bin_offset = bin_off + 8
            if bin_offset + bin_len > actual:
                raise GlbError('BIN chunk exceeds file length')
        else:
            bin_len = 0
            bin_offset = None
    return {
        'path': path, 'data': data,
        'bin_offset': bin_offset, 'bin_length': bin_len,
        'file_size': actual,
    }


def image_payloads(info: dict) -> list[dict]:
    """List image payload spans, without reading them.

    Supports standard self-contained GLB images in bufferViews.
    External URI images cannot be verified and cause strict-mode failure.
    """
    gltf = info['data']
    views = gltf.get('bufferViews', [])
    images = gltf.get('images', [])
    result = []
    for i, img in enumerate(images):
        name = img.get('name', f'image_{i}')
        if 'bufferView' not in img:
            raise GlbError(f'Image {name!r} is not embedded as a GLB bufferView; cannot verify byte preservation.')
        view_ix = img['bufferView']
        try:
            bv = views[view_ix]
        except (KeyError, IndexError, TypeError) as exc:
            raise GlbError(f'Image {name!r} uses an invalid bufferView') from exc
        if bv.get('buffer', 0) != 0:
            raise GlbError('Only the GLB internal buffer can be verified')
        length = int(bv['byteLength'])
        offset = int(bv.get('byteOffset', 0))
        if info['bin_offset'] is None or length < 0 or offset < 0 or offset + length > info['bin_length']:
            raise GlbError(f'Image {name!r} has invalid BIN span')
        result.append({
            'name': name,
            'length': length,
            'offset': info['bin_offset'] + offset,
            'mimeType': img.get('mimeType', 'unknown'),
        })
    return result


def hash_file_span(path: Path, offset: int, size: int) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as f:
        f.seek(offset)
        rest = size
        while rest:
            chunk = f.read(min(READ_CHUNK, rest))
            if not chunk:
                raise GlbError('Could not read full image payload')
            digest.update(chunk)
            rest -= len(chunk)
    return digest.hexdigest()


def texture_manifest(info: dict) -> list[dict]:
    items = image_payloads(info)
    for item in items:
        item['sha256'] = hash_file_span(info['path'], item['offset'], item['length'])
    return items


def tri_count(gltf: dict) -> int:
    accessors = gltf.get('accessors', [])
    total = 0
    for mesh in gltf.get('meshes', []):
        for primitive in mesh.get('primitives', []):
            if primitive.get('mode', 4) != 4:  # glTF TRIANGLES only
                continue
            idx = primitive.get('indices')
            try:
                if idx is not None:
                    count = int(accessors[idx]['count'])
                else:
                    pos = primitive['attributes']['POSITION']
                    count = int(accessors[pos]['count'])
                total += count // 3
            except (IndexError, KeyError, TypeError, ValueError):
                continue
    return total


def uv_primitive_count(gltf: dict) -> int:
    return sum(1 for mesh in gltf.get('meshes', [])
               for p in mesh.get('primitives', [])
               if 'TEXCOORD_0' in p.get('attributes', {}))


def manifest_summary(info: dict, *, hash_images: bool) -> dict:
    gltf = info['data']
    images = texture_manifest(info) if hash_images else image_payloads(info)
    return {
        'file': str(info['path']),
        'size_bytes': info['file_size'],
        'triangles': tri_count(gltf),
        'meshes': len(gltf.get('meshes', [])),
        'materials': len(gltf.get('materials', [])),
        'images': len(images),
        'uv_primitive_count': uv_primitive_count(gltf),
        'image_data': [
            {k: item[k] for k in ('name', 'mimeType', 'length', 'sha256') if k in item}
            for item in images
        ],
    }


def verify_texture_equivalence(src_info: dict, dst_info: dict) -> dict:
    src = manifest_summary(src_info, hash_images=True)
    dst = manifest_summary(dst_info, hash_images=True)
    src_hashes = {im['sha256'] for im in src['image_data']}
    dst_hashes = {im['sha256'] for im in dst['image_data']}
    missing = src_hashes - dst_hashes
    added = dst_hashes - src_hashes
    if missing or added:
        raise GlbError(
            f'Texture bytes changed or texture removed: {len(missing)} original unique image(s) missing, '
            f'{len(added)} new unique image(s). Output rejected.'
        )
    # If source has UVs in any primitives, output must have at least one UV-bearing primitive.
    if src['uv_primitive_count'] and not dst['uv_primitive_count']:
        raise GlbError('UV coordinates disappeared entirely from output; output rejected.')
    return {'textures_byte_identical': True,
            'images_original': src['images'], 'images_output': dst['images'],
            'unique_image_payloads': len(src_hashes),
            'uv_present_in_output': bool(dst['uv_primitive_count'])}


def collect_glbs(raw_paths: list[str]) -> list[Path]:
    found: dict[str, Path] = {}
    for text in raw_paths:
        item = Path(text.strip('" ')).expanduser()
        if not item.exists():
            print_flush(f'[SKIP] Not found: {item}')
            continue
        candidates = [item] if item.is_file() else sorted(item.rglob('*.glb'))
        for candidate in candidates:
            if candidate.suffix.lower() != '.glb':
                continue
            # Do not recurse into own previous output folders.
            if any(s in {'GLB_LOWPOLY_OUTPUT', '_TEXTURE_CHECK_FAILED'} for s in candidate.parts):
                continue
            found[str(candidate.resolve()).casefold()] = candidate.resolve()
    return list(found.values())


def resolve_engine() -> Path | None:
    env = os.environ.get('GLTFPACK_EXE')
    candidates = [Path(env)] if env else []
    candidates.append(ENGINE_PATH)
    from_path = shutil.which('gltfpack')
    if from_path:
        candidates.append(Path(from_path))
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def download_engine() -> int:
    ENGINE_DIR.mkdir(parents=True, exist_ok=True)
    print_flush('Downloading official meshoptimizer gltfpack for Windows (first-time setup).')
    print_flush('Source:', RELEASE_PAGE)
    request = urllib.request.Request(
        RELEASE_API,
        headers={'User-Agent': 'GLB-LowPoly-TextureSafe-Optimizer/1.0',
                 'Accept': 'application/vnd.github+json'},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            release = json.load(response)
        assets = release.get('assets', [])
        suitable = []
        for a in assets:
            name = a.get('name', '').lower()
            if not ('gltfpack' in name and ('windows' in name or 'win' in name)):
                continue
            if not (name.endswith('.zip') or name.endswith('.exe')):
                continue
            suitable.append(a)
        if not suitable:
            raise RuntimeError('No Windows gltfpack asset located. Available assets: ' +
                               ', '.join(a.get('name', '?') for a in assets))
        suitable.sort(key=lambda a: (0 if a['name'].lower().endswith('.zip') else 1,
                                     len(a.get('name', ''))))
        asset = suitable[0]
        print_flush('Official release asset:', asset['name'])
        url = asset['browser_download_url']
        with tempfile.TemporaryDirectory(prefix='gltfpack_install_') as tempdir:
            local = Path(tempdir) / asset['name']
            request = urllib.request.Request(url, headers={'User-Agent': 'GLB-LowPoly-TextureSafe-Optimizer/1.0'})
            with urllib.request.urlopen(request, timeout=120) as response, local.open('wb') as f:
                shutil.copyfileobj(response, f, length=READ_CHUNK)
            if local.suffix.lower() == '.zip':
                with zipfile.ZipFile(local) as archive:
                    members = [m for m in archive.infolist()
                               if not m.is_dir() and Path(m.filename).name.lower() == 'gltfpack.exe']
                    if not members:
                        raise RuntimeError('Downloaded ZIP does not contain gltfpack.exe')
                    # Do not zip-extract arbitrary paths; extract exact executable payload only.
                    with archive.open(members[0]) as src, (ENGINE_PATH.with_suffix('.partial')).open('wb') as out:
                        shutil.copyfileobj(src, out)
            else:
                shutil.copyfile(local, ENGINE_PATH.with_suffix('.partial'))
            partial = ENGINE_PATH.with_suffix('.partial')
            with partial.open('rb') as f:
                magic = f.read(2)
            if magic != b'MZ':
                partial.unlink(missing_ok=True)
                raise RuntimeError('Downloaded file is not a Windows PE executable; refusing to install.')
            partial.replace(ENGINE_PATH)
        print_flush('[OK] Engine installed:', ENGINE_PATH)
        try:
            subprocess.run([str(ENGINE_PATH), '-h'], capture_output=True, timeout=15)
        except Exception:
            pass
        return 0
    except Exception as exc:
        print_flush('[ERROR] Automatic installation failed:', exc)
        print_flush('Manual alternative: download the Windows gltfpack package from', RELEASE_PAGE)
        print_flush('Place gltfpack.exe in:', ENGINE_DIR)
        return 1


