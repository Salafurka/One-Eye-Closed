# Texture-only GLB repack: preserve all mesh bufferViews and UV accessors.
from __future__ import annotations
import json
from pathlib import Path
import struct
from PIL import Image
from glb_core import GLB_MAGIC, BIN_TAG, JSON_TAG, GlbError, read_glb_index, print_flush
BLOCK_SIZE = 4*1024*1024
MAX_GLB = 0xFFFFFFFF

def copy_span(source, destination, size: int):
    remaining = size
    while remaining:
        block = source.read(min(BLOCK_SIZE, remaining))
        if not block:
            raise GlbError(f'Unexpected EOF while copying {size} bytes')
        destination.write(block)
        remaining -= len(block)


def pad4(destination):
    count = (-destination.tell()) % 4
    if count:
        destination.write(b'\0' * count)


def resample_view(image_source: Path, offset: int, size: int,
                  target_size: int, dest, mime: str, scratch: Path) -> dict:
    """Read a single embedded image, downscale in Pillow, append new bytes to dest.

    Uses small on-disk temporary image files instead of holding original encoded
    image bytes and the output in memory simultaneously.
    """
    original_file = scratch / 'source_image.bin'
    optimized_file = scratch / 'resampled_image.bin'
    with image_source.open('rb') as src, original_file.open('wb') as f:
        src.seek(offset)
        copy_span(src, f, size)

    with Image.open(original_file) as im:
        actual_format = im.format
        original_wh = im.size
        if max(original_wh) <= target_size:
            # Preserve existing image bytes (no upscaling, no quality change).
            return {'changed': False, 'original': list(original_wh),
                    'output': list(original_wh), 'payload': original_file,
                    'new_length': size, 'format': actual_format}
        # Keep original aspect ratio and don't crop or change UV mapping.
        scale = target_size / max(original_wh)
        new_wh = tuple(max(1, int(round(c * scale))) for c in original_wh)
        print_flush('    image', original_wh, '->', new_wh, f'({mime})')
        # thumbnail uses reducing_gap to avoid aliasing on 8K -> 1K / 2K.
        im.thumbnail(new_wh, resample=Image.Resampling.LANCZOS, reducing_gap=3.0)
        if mime == 'image/jpeg':
            if im.mode not in ('RGB', 'L'):
                im = im.convert('RGB')
            im.save(optimized_file, format='JPEG', quality=94,
                    subsampling=0, optimize=True)
        elif mime == 'image/png':
            if im.mode not in ('RGB', 'RGBA', 'L', 'LA', 'P', '1', 'I;16'):
                im = im.convert('RGBA')
            im.save(optimized_file, format='PNG', compress_level=6)
        else:
            raise GlbError(f'Unsupported image type for resampling: {mime}')
        return {'changed': True, 'original': list(original_wh),
                'output': list(im.size), 'payload': optimized_file,
                'new_length': optimized_file.stat().st_size,
                'format': actual_format}


def repack_with_resized_images(source: Path, target: Path,
                               max_dim: int, scratch: Path) -> list[dict]:
    """Create a standard GLB with the same geometry/accessors, UVs and materials.

    Only image bufferViews are replaced. Repack *all* bufferViews using a streaming
    pass and update each byteOffset to remove the original full-res payloads.
    This guarantees that reducing texture size actually reduces GLB payload.
    """
    info = read_glb_index(source)
    gltf = info['data']
    if info['bin_offset'] is None:
        raise GlbError('GLB has no BIN chunk')
    views = gltf.get('bufferViews', [])
    if not gltf.get('buffers'):
        raise GlbError('GLB has no buffers')
    if len(gltf['buffers']) > 1:
        raise GlbError('Multiple glTF buffers unsupported; no changes made')

    # Index image views by bufferView; do not alter image indices or material references.
    image_view = {}
    for i, img in enumerate(gltf.get('images', [])):
        if 'bufferView' not in img:
            raise GlbError(f'Image {i} is external or uses URI; cannot resize safely')
        mime = img.get('mimeType', '')
        if mime not in ('image/png', 'image/jpeg'):
            raise GlbError(f'Image {i} uses {mime or "unknown MIME"}; only PNG/JPEG supported')
        idx = img['bufferView']
        if idx in image_view and image_view[idx] != mime:
            raise GlbError(f'Inconsistent image MIME type sharing bufferView {idx}')
        image_view[idx] = mime

    binary_temp = scratch / 'new_buffer.bin'
    images_log = []
    with source.open('rb') as src, binary_temp.open('wb') as out:
        for index, view in enumerate(views):
            if view.get('buffer', 0) != 0:
                raise GlbError('Nonzero glTF buffer index is unsupported')
            off = int(view.get('byteOffset', 0))
            length = int(view['byteLength'])
            if off < 0 or length < 0 or off + length > info['bin_length']:
                raise GlbError(f'Invalid bufferView {index} extent')
            pad4(out)
            new_off = out.tell()
            if index in image_view:
                image_meta = resample_view(
                    source, info['bin_offset'] + off, length,
                    max_dim, out, image_view[index], scratch,
                )
                with image_meta['payload'].open('rb') as im_src:
                    copy_span(im_src, out, image_meta['new_length'])
                view['byteLength'] = image_meta['new_length']
                images_log.append({
                    'bufferView': index,
                    'from': image_meta['original'],
                    'to': image_meta['output'],
                    'changed': image_meta['changed'],
                    'mimeType': image_view[index],
                    'before_bytes': length,
                    'after_bytes': image_meta['new_length'],
                })
            else:
                src.seek(info['bin_offset'] + off)
                copy_span(src, out, length)
            view['byteOffset'] = new_off
        pad4(out)
        new_bin_size = out.tell()

    if new_bin_size > MAX_GLB:
        raise GlbError('Final GLB BIN exceeds 32-bit GLB size limit')
    gltf['buffers'][0]['byteLength'] = new_bin_size
    # Saving as glTF JSON + BIN: deliberately no extra texture / material transformations.
    encoded_json = json.dumps(gltf, ensure_ascii=False,
                              separators=(',', ':')).encode('utf-8')
    encoded_json += b' ' * ((-len(encoded_json)) % 4)
    total_size = 12 + 8 + len(encoded_json) + 8 + new_bin_size
    if total_size > MAX_GLB:
        raise GlbError('Final GLB exceeds 4 GiB format limit. Split the scene.')
    with target.open('wb') as dst, binary_temp.open('rb') as inp:
        dst.write(struct.pack('<4sII', GLB_MAGIC, 2, total_size))
        dst.write(struct.pack('<I4s', len(encoded_json), JSON_TAG))
        dst.write(encoded_json)
        dst.write(struct.pack('<I4s', new_bin_size, BIN_TAG))
        copy_span(inp, dst, new_bin_size)
    return images_log


