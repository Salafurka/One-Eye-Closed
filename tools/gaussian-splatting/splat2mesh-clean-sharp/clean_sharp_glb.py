#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Splat2Mesh v3 - conservative speckle cleanup and clarity for existing GLB textures.

Does not touch meshes, triangles, UV coordinates, transforms or existing materials;
appends enhanced textures as new GLB buffer views and updates only image references.
See README_PL.txt for details and limitations.
"""
from __future__ import annotations
import argparse
import io
import json
import os
from pathlib import Path
import struct
import sys
import time

import cv2
import numpy as np
from PIL import Image

JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942

PRESETS = {
    # speckle threshold controls whether a pixel is replaced with its 3x3 / 5x5 median
    # brightness contrast in 0..255. Higher threshold = less removal.
    "natural": {
        "median_size": 3, "speckle_threshold": 48,
        "bilateral_d": 5, "bilateral_color": 36, "bilateral_space": 2.0,
        "bilateral_blend": 0.55,
        "unsharp": 0.32, "unsharp_sigma": 1.0,
    },
    "strong": {
        "median_size": 5, "speckle_threshold": 34,
        "bilateral_d": 7, "bilateral_color": 49, "bilateral_space": 2.8,
        "bilateral_blend": 0.74,
        "unsharp": 0.46, "unsharp_sigma": 1.15,
    },
}


def log(*msg):
    print(time.strftime('[%H:%M:%S]'), *msg, flush=True)


def improve_rgb(rgb: np.ndarray, mode: str, tile_size: int = 512) -> np.ndarray:
    """Tiled texture cleanup. Non-UV atlas gaps are unchanged.

    Avoid sampling across atlas islands by (a) only processing the inner part of
    populated texels, and (b) leaving 3+ px next to the gap unchanged. Colors
    of isolated blank texels inside an island can be estimated from local median.
    """
    cfg = PRESETS[mode]
    h, w, channels = rgb.shape
    if channels != 3: raise ValueError('Expected RGB input')
    out = np.empty_like(rgb)
    halo = 18
    # cv2 operation on 8K is memory-intensive; process 512x512 tiles with overlap.
    total_tiles = ((h + tile_size - 1) // tile_size) * ((w + tile_size - 1) // tile_size)
    tile_number = 0
    for y in range(0, h, tile_size):
        for x in range(0, w, tile_size):
            y1 = min(y + tile_size, h)
            x1 = min(x + tile_size, w)
            ey0 = max(y - halo, 0)
            ey1 = min(y1 + halo, h)
            ex0 = max(x - halo, 0)
            ex1 = min(x1 + halo, w)
            src = np.ascontiguousarray(rgb[ey0:ey1, ex0:ex1])
            # 0 is atlas background in v2. Close tiny holes from black single-pixel speckles;
            # erode to keep several pixels next to chart edges untouched.
            # Keep saturated colors valid even when one RGB channel is zero.
            nonzero = np.where(np.any(src != 0, axis=2), 255, 0).astype(np.uint8)
            closed = cv2.morphologyEx(nonzero, cv2.MORPH_CLOSE,
                        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
            safe = cv2.erode(closed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) != 0
            # The median is used ONLY on strong outlier texels, preserving most detail.
            median = cv2.medianBlur(src, cfg['median_size'])
            delta = np.max(np.abs(src.astype(np.int16) - median.astype(np.int16)), axis=2)
            change_spot = (delta > cfg['speckle_threshold']) & safe
            denoised = src.copy()
            denoised[change_spot] = median[change_spot]
            # Edge-preserving smooth: neighboring colors are mixed only when fairly close.
            bilateral = cv2.bilateralFilter(denoised, cfg['bilateral_d'],
                                            cfg['bilateral_color'], cfg['bilateral_space'])
            cleaned = cv2.addWeighted(denoised, 1.0 - cfg['bilateral_blend'],
                                      bilateral, cfg['bilateral_blend'], 0)
            # Local clarity (unsharp mask) applied only AFTER removing impulsive noise.
            blurred = cv2.GaussianBlur(cleaned, (0, 0), sigmaX=cfg['unsharp_sigma'])
            sharp = cv2.addWeighted(cleaned, 1.0 + cfg['unsharp'],
                                    blurred, -cfg['unsharp'], 0)
            cy0 = y - ey0
            cx0 = x - ex0
            cy1 = cy0 + y1 - y
            cx1 = cx0 + x1 - x
            center_original = src[cy0:cy1, cx0:cx1]
            center_result = sharp[cy0:cy1, cx0:cx1]
            safe_center = safe[cy0:cy1, cx0:cx1]
            # Keep UV-chart edges and background bitwise identical to source image.
            final = center_original.copy()
            final[safe_center] = center_result[safe_center]
            out[y:y1, x:x1] = final
            tile_number += 1
            if tile_number % 16 == 0 or tile_number == total_tiles:
                log(f'  Texture tiles: {tile_number}/{total_tiles}')
    return out


def improve_image(im: Image.Image, mode: str) -> Image.Image:
    if im.mode == 'RGBA':
        alpha = im.getchannel('A')
        rgb = np.asarray(im.convert('RGB'), dtype=np.uint8)
        improved = Image.fromarray(improve_rgb(rgb, mode), mode='RGB')
        improved.putalpha(alpha)
    else:
        rgb = np.asarray(im.convert('RGB'), dtype=np.uint8)
        improved = Image.fromarray(improve_rgb(rgb, mode), mode='RGB')
    # Pixel dimensions unchanged, no resize or resampling.
    return improved


def read_glb_structure(src_path: Path):
    with src_path.open('rb') as f:
        header = f.read(12)
        if len(header) != 12:
            raise ValueError('Incomplete GLB header')
        magic, version, total_size = struct.unpack('<4sII', header)
        if magic != b'glTF' or version != 2:
            raise ValueError('Only binary GLB 2.0 is supported')
        if total_size != src_path.stat().st_size:
            raise ValueError('GLB file length mismatch / truncated file')
        json_len, json_type = struct.unpack('<II', f.read(8))
        if json_type != JSON_CHUNK or json_len > 64 * 1024 * 1024:
            raise ValueError('Invalid or oversized GLB JSON chunk')
        gltf = json.loads(f.read(json_len).decode('utf-8').rstrip('\x00 \n\t'))
        bin_len, bin_type = struct.unpack('<II', f.read(8))
        if bin_type != BIN_CHUNK:
            raise ValueError('Second GLB chunk must be binary BIN')
        bin_pos = f.tell()
        if bin_pos + bin_len != total_size:
            raise ValueError('Additional or invalid GLB chunks are not supported')
    return gltf, bin_pos, bin_len


def iter_basecolor_images(gltf: dict):
    texture_list = gltf.get('textures', [])
    images = gltf.get('images', [])
    found = set()
    for material in gltf.get('materials', []):
        tex_dict = material.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if tex_dict is None:
            continue
        tid = tex_dict.get('index', -1)
        if not isinstance(tid, int) or not (0 <= tid < len(texture_list)):
            continue
        t = texture_list[tid]
        iid = t.get('source')
        if iid is None: # external basis texture extensions unsupported
            continue
        if isinstance(iid, int) and 0 <= iid < len(images):
            found.add(iid)
    return sorted(found)


def copy_bytes(src_file, dst_file, length, blocksize=8*1024*1024):
    remaining = length
    while remaining:
        chunk = src_file.read(min(blocksize, remaining))
        if not chunk: raise EOFError('Unexpected EOF while streaming GLB')
        dst_file.write(chunk)
        remaining -= len(chunk)


def process_glb(path: Path, mode: str, outdir: Path | None):
    gltf, bin_pos, bin_len = read_glb_structure(path)
    image_indices = iter_basecolor_images(gltf)
    if not image_indices:
        raise ValueError('No embedded baseColor textures found in GLB; cannot process this file automatically')
    materials = gltf.get('materials', [])
    log('GLB:', path.name, '| materials:',len(materials), '| baseColor images:',len(image_indices))
    outdir = outdir or (path.parent / (path.stem + '_CLEAN_SHARP'))
    outdir.mkdir(parents=True, exist_ok=True)
    textures_to_append = []
    for iid in image_indices:
        image_desc = gltf['images'][iid]
        if 'bufferView' not in image_desc:
            log('SKIP externally linked image index',iid,'(no bufferView)')
            continue
        bv = gltf['bufferViews'][image_desc['bufferView']]
        if bv.get('buffer', 0) != 0:
            log('SKIP non-default GLB buffer:', iid)
            continue
        raw_img_offset = int(bv.get('byteOffset', 0))
        raw_img_size = int(bv['byteLength'])
        if raw_img_offset < 0 or raw_img_offset + raw_img_size > bin_len:
            raise ValueError('Texture image offset outside binary buffer')
        log(f'Enhancing embedded image #{iid}: {raw_img_size/1048576:.1f} MB ...')
        with path.open('rb') as f:
            f.seek(bin_pos + raw_img_offset)
            payload = f.read(raw_img_size)
        with Image.open(io.BytesIO(payload)) as in_img:
            in_img.load()
            resolution = f'{in_img.width}x{in_img.height}'
            if in_img.width > 16384 or in_img.height > 16384:
                raise ValueError('Image is over 16K; avoid out-of-memory processing')
            log('  Original resolution:',resolution)
            new_img = improve_image(in_img, mode)
        img_path = outdir / (f'{path.stem}_BaseColor_{iid}_{resolution}_{mode.upper()}.png')
        new_img.save(img_path, 'PNG', compress_level=3)
        png_size = img_path.stat().st_size
        log(f'  Enhanced PNG ({png_size/1048576:.1f} MB):', img_path)
        textures_to_append.append((iid, img_path, png_size))
        del payload, new_img

    if not textures_to_append:
        raise RuntimeError('No supported embedded baseColor images were processed')

    new_bin_len = bin_len
    for iid, tex_path, size in textures_to_append:
        offset = new_bin_len
        # We append a NEW view. All original geometry, UV, materials and views stay as-is.
        view_index = len(gltf['bufferViews'])
        gltf['bufferViews'].append({'buffer': 0, 'byteOffset': offset, 'byteLength': size})
        gltf['images'][iid]['bufferView'] = view_index
        gltf['images'][iid]['mimeType'] = 'image/png'
        gltf['images'][iid].pop('uri', None)
        new_bin_len += size + (-size % 4)
    gltf['buffers'][0]['byteLength'] = new_bin_len
    encoded_json = json.dumps(gltf, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    encoded_json += b' ' * (-len(encoded_json) % 4)
    output_glb = outdir / (path.stem + '_CLEAN_' + mode.upper() + '.glb')
    new_total = 12 + 8 + len(encoded_json) + 8 + new_bin_len
    if new_total >= 2**32:
        raise ValueError('Result would exceed 4 GiB GLB container limit. Use PNG-only mode instead.')

    log('Writing GLB without altering original geometry/UVs...')
    with path.open('rb') as src, output_glb.open('wb') as dst:
        dst.write(struct.pack('<4sII', b'glTF', 2, new_total))
        dst.write(struct.pack('<II', len(encoded_json), JSON_CHUNK))
        dst.write(encoded_json)
        dst.write(struct.pack('<II', new_bin_len, BIN_CHUNK))
        src.seek(bin_pos)
        copy_bytes(src, dst, bin_len)
        for iid, tex_path, size in textures_to_append:
            with tex_path.open('rb') as tex:
                copy_bytes(tex, dst, size)
            dst.write(b'\x00' * (-size % 4))
    # Structural sanity check (only reads metadata)
    gltf_check, _, bin_check = read_glb_structure(output_glb)
    if bin_check != new_bin_len or len(gltf_check.get('bufferViews',[])) != len(gltf['bufferViews']):
        raise RuntimeError('Post-export GLB structure validation failed')
    log('SUCCESS:', output_glb)
    log('Note: Original texture bytes remain unused inside GLB, so final GLB can grow.')
    return output_glb


def main():
    p = argparse.ArgumentParser(description='Remove speckles and increase clarity in existing 8K GLB base color textures, preserving UVs.')
    p.add_argument('input', type=Path, help='Existing .glb or .png file')
    p.add_argument('--mode', choices=sorted(PRESETS), default='natural')
    p.add_argument('--outdir', type=Path, default=None)
    a = p.parse_args()
    if not a.input.is_file(): p.error('Input file does not exist: ' + str(a.input))
    if a.input.suffix.lower() == '.glb':
        process_glb(a.input, a.mode, a.outdir)
    elif a.input.suffix.lower() in ('.png','.jpg','.jpeg'):
        output_dir = a.outdir or a.input.parent
        output_dir.mkdir(parents=True,exist_ok=True)
        with Image.open(a.input) as im:
            im.load()
            log('Processing', a.input.name, f'{im.width}x{im.height}')
            filtered = improve_image(im, a.mode)
        new_path = output_dir / (a.input.stem + '_CLEAN_' + a.mode.upper() + '.png')
        filtered.save(new_path,'PNG',compress_level=3)
        log('SUCCESS:', new_path)
    else:
        p.error('Use an existing .glb or .png/.jpg, not a PLY. The Gaussian PLY is not needed for this step.')

if __name__ == '__main__':
    try:
        main()
    except Exception as ex:
        import traceback
        traceback.print_exc()
        log('ERROR:', ex)
        sys.exit(1)
