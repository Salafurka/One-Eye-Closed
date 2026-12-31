#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Splat2Mesh B53 v1: standard binary 3D Gaussian Splat PLY -> low-poly textured GLB.
External converter to prevent Blender project crashes. Does not reproduce
view-dependent radiance; only the SH degree-0 diffuse appearance.
"""
from __future__ import annotations
import argparse
import gc
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import open3d as o3d
import trimesh
import xatlas

C0 = 0.28209479177387814
PLY_TYPES = {
    "char": "i1", "int8": "i1", "uchar": "u1", "uint8": "u1",
    "short": "<i2", "int16": "<i2", "ushort": "<u2", "uint16": "<u2",
    "int": "<i4", "int32": "<i4", "uint": "<u4", "uint32": "<u4",
    "float": "<f4", "float32": "<f4", "double": "<f8", "float64": "<f8",
}


def log(*args):
    print(time.strftime("[%H:%M:%S]"), *args, flush=True)


def read_ply_mmap(path):
    """Map raw binary little endian PLY without loading its 1 GB vertices into RAM."""
    with open(path, 'rb') as f:
        if f.readline().strip() != b'ply':
            raise ValueError('Not a PLY file')
        vertex_count = None
        props = []
        section = None
        fmt = None
        for _ in range(1000):
            raw = f.readline()
            if not raw:
                raise ValueError('PLY has no end_header')
            s = raw.decode('ascii', 'replace').strip()
            bits = s.split()
            if s == 'end_header':
                offset = f.tell()
                break
            if len(bits) >= 2 and bits[0] == 'format':
                fmt = bits[1]
            if len(bits) >= 3 and bits[0] == 'element':
                section = bits[1]
                if section == 'vertex':
                    vertex_count = int(bits[2])
            elif bits and bits[0] == 'property' and section == 'vertex':
                if bits[1] == 'list':
                    raise ValueError('Variable-length vertex properties not supported')
                if bits[1] not in PLY_TYPES:
                    raise ValueError('Unsupported property type: ' + bits[1])
                props.append((bits[2], PLY_TYPES[bits[1]]))
        else:
            raise ValueError('PLY header exceeded 1000 lines')
    if fmt != 'binary_little_endian':
        raise ValueError('Use an uncompressed binary_little_endian Gaussian PLY, not SPZ or ASCII PLY')
    if not vertex_count or not props:
        raise ValueError('No PLY vertices')
    dtype = np.dtype(props)
    if offset + vertex_count * dtype.itemsize > os.path.getsize(path):
        raise ValueError('PLY is truncated or vertex property layout is unsupported')
    raw = np.memmap(path, dtype=dtype, mode='r', offset=offset, shape=(vertex_count,))
    return raw


def to_points_and_colors(raw, max_points, opacity_min, seed):
    required = ('x','y','z')
    if any(k not in raw.dtype.names for k in required):
        raise ValueError('Missing x/y/z positions in PLY')
    count = len(raw)
    rng = np.random.default_rng(seed)
    # prefilter a controlled random sample; avoid materializing all 1GB struct rows
    initial_n = min(count, max_points * 3)
    idx = np.sort(rng.choice(count, initial_n, replace=False)) if initial_n < count else np.arange(count)
    x, y, z = (np.asarray(raw[k][idx], dtype=np.float32) for k in required)
    pos = np.column_stack((x,y,z))
    keys = raw.dtype.names
    if all(('f_dc_'+str(i)) in keys for i in range(3)):
        sh = np.column_stack([np.asarray(raw['f_dc_'+str(i)][idx], dtype=np.float32) for i in range(3)])
        rgb = np.clip(0.5 + C0 * sh, 0.0, 1.0)
        source_colors = 'SH DC (view-independent, not full 3DGS shading)'
    elif all(k in keys for k in ('red','green','blue')):
        rgb = np.column_stack([np.asarray(raw[k][idx], dtype=np.float32) for k in ('red','green','blue')]) / 255.0
        rgb = np.clip(rgb, 0, 1)
        source_colors = 'RGB vertex colors'
    else:
        raise ValueError('Missing f_dc_0/1/2 (or red/green/blue): cannot preserve splat colors')
    if 'opacity' in keys:
        raw_op = np.asarray(raw['opacity'][idx], dtype=np.float32)
        # Standard 3DGS opacity is stored as logit
        op = 1.0 / (1.0 + np.exp(-np.clip(raw_op, -40, 40)))
    elif 'alpha' in keys:
        op = np.asarray(raw['alpha'][idx], dtype=np.float32)
    else:
        op = np.ones(len(idx), dtype=np.float32)
    good = np.isfinite(pos).all(axis=1) & np.isfinite(rgb).all(axis=1) & np.isfinite(op) & (op >= opacity_min)
    pos, rgb, op = pos[good], rgb[good], op[good]
    if len(pos) < 200:
        raise ValueError('Too few useful visible splats after opacity filtering')
    if len(pos) > max_points:
        # Weighted random selection favors more opaque splats, but keeps geographic coverage
        weights = (0.15 + 0.85 * op.astype(np.float64))
        weights /= weights.sum()
        take = rng.choice(len(pos), max_points, replace=False, p=weights)
        pos, rgb, op = pos[take], rgb[take], op[take]
    return pos, rgb, source_colors


def reconstruction(points, colors, depth, faces, trim, normal_k, reduce_percent=None):
    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(points.astype(np.float64))
    cloud.colors = o3d.utility.Vector3dVector(colors.astype(np.float64))
    log('Estimating point-cloud normals ...')
    cloud.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamKNN(knn=normal_k))
    try:
        cloud.orient_normals_consistent_tangent_plane(k=min(16, normal_k))
    except Exception as exc:
        log('Normal orientation warning:', exc)
        bbox = cloud.get_axis_aligned_bounding_box()
        center = bbox.get_center()
        ext = max(bbox.get_extent())
        cloud.orient_normals_towards_camera_location(center + np.array([0., 0., ext*2]))
    log('Poisson reconstruction depth=', depth)
    mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
        cloud, depth=depth, width=0, scale=1.1, linear_fit=False, n_threads=4)
    if len(mesh.triangles) == 0:
        raise RuntimeError('Poisson returned empty mesh')
    if trim > 0:
        dens = np.asarray(densities)
        cutoff = float(np.quantile(dens, trim))
        mesh.remove_vertices_by_mask(dens < cutoff)
        log('Low-density trim quantile=', trim)
    mesh.remove_degenerate_triangles()
    mesh.remove_duplicated_triangles()
    mesh.remove_unreferenced_vertices()
    raw_faces = len(mesh.triangles)
    log('Raw reconstructed mesh triangles=', raw_faces)
    if reduce_percent is None:
        # Legacy behavior: -target-faces is an absolute limit.
        target = min(raw_faces, faces) if faces else raw_faces
    else:
        # User-selected percentage is relative to raw reconstructed mesh.
        # Absolute cap prevents unbounded UV baking on giant scenes.
        target_by_percent = max(100, int(round(raw_faces * (1.0 - reduce_percent / 100.0))))
        target = min(target_by_percent, faces) if faces else target_by_percent
        if target < target_by_percent:
            log(f'ATTENTION: safety cap {faces:,} triangles limits the output below the requested percent target.')
        log(f'Reduction requested={reduce_percent}% from raw mesh. Percentage target={target_by_percent:,}. Final cap target={target:,}')
    if len(mesh.triangles) > target:
        log('Quadric decimation target=', target)
        mesh = mesh.simplify_quadric_decimation(target_number_of_triangles=target)
        mesh.remove_degenerate_triangles()
        mesh.remove_unreferenced_vertices()
    actual_faces = len(mesh.triangles)
    log(f'ACTUAL TRIANGLES: {raw_faces:,} -> {actual_faces:,} ({(1-actual_faces/max(1,raw_faces))*100:.2f}% reduced)')
    if len(mesh.triangles) < 20:
        raise RuntimeError('Output mesh has too few faces')
    v = np.asarray(mesh.vertices, dtype=np.float32).copy()
    f = np.asarray(mesh.triangles, dtype=np.int32).copy()
    return v, f, raw_faces




def make_uv_atlas(verts, faces, size, padding):
    """UV atlas with padding expressed in pixels at requested resolution."""
    atlas = xatlas.Atlas()
    atlas.add_mesh(np.ascontiguousarray(verts, dtype=np.float32),
                   np.ascontiguousarray(faces, dtype=np.uint32))
    pack = xatlas.PackOptions()
    pack.resolution = int(size)
    pack.padding = int(padding)
    pack.bilinear = True
    # xatlas python API >= 0.0.11; robust fallback to parametrize if needed
    atlas.generate(pack_options=pack)
    vmapping, faces2, uvs = atlas[0]
    vmapping = np.asarray(vmapping, dtype=np.int64)
    faces2 = np.asarray(faces2, dtype=np.int32)
    uvs = np.asarray(uvs, dtype=np.float32)
    if len(faces2) != len(faces) or len(uvs) != len(vmapping):
        raise RuntimeError('Invalid xatlas output (UV / faces mismatch)')
    if not np.isfinite(uvs).all() or (uvs.min() < -0.001) or (uvs.max() > 1.001):
        raise RuntimeError('Invalid UV coordinates returned by xatlas')
    return verts[vmapping], faces2, np.clip(uvs, 0, 1)


def groups_by_xy_tiles(verts, faces, tiles):
    """Partition faces by centroid (without changing coordinates)."""
    if tiles == 1:
        return [(0, faces)]
    center = (verts[faces[:, 0]] + verts[faces[:, 1]] + verts[faces[:, 2]]) / 3.0
    bbmin = np.min(verts[:, :2], axis=0)
    bbmax = np.max(verts[:, :2], axis=0)
    denom = np.maximum(bbmax - bbmin, 0.00001)
    ix = np.clip(((center[:, 0] - bbmin[0]) / denom[0] * tiles).astype(np.int32), 0, tiles - 1)
    iy = np.clip(((center[:, 1] - bbmin[1]) / denom[1] * tiles).astype(np.int32), 0, tiles - 1)
    ids = iy * tiles + ix
    result = []
    for i in range(tiles * tiles):
        this = faces[ids == i]
        if len(this) > 0:
            result.append((i, this))
    return result


def compact_vertices(verts, faces):
    used, faces2 = np.unique(faces.reshape(-1), return_inverse=True)
    faces2 = faces2.reshape(-1, 3).astype(np.int32)
    return np.asarray(verts[used], dtype=np.float32), faces2


def bake_hq(verts, faces, colors_tree, ref_colors, size, padding, color_neighbors, sharpness,
            pixel_batch=140000, progress_every=15000):
    log('Creating UV atlas:', len(faces), 'faces,', size, 'pixels, padding:', padding)
    uvverts, uvfaces, uvs = make_uv_atlas(verts, faces, size, padding)
    # Allocate only uint8 RGB plus an occupancy mask; avoid full float 8K surfaces.
    image = np.zeros((size, size, 3), dtype=np.uint8)
    filled = np.zeros((size, size), dtype=np.bool_)
    image_flat = image.reshape(-1, 3)
    filled_flat = filled.reshape(-1)
    pending_xyz = []
    pending_idx = []
    in_batch = 0
    baked_pixels = 0
    face_count = len(uvfaces)

    def flush_batch():
        nonlocal pending_xyz, pending_idx, in_batch, baked_pixels
        if not pending_idx:
            return
        query_xyz = np.concatenate(pending_xyz, axis=0)
        tex_ids = np.concatenate(pending_idx, axis=0)
        # kNN color sampling (dense splats), not upscaled textures.
        dist, nn = colors_tree.query(query_xyz, k=color_neighbors, workers=2)
        if color_neighbors == 1:
            sampled_colors = np.asarray(ref_colors[nn], dtype=np.float32)
        else:
            dist = np.asarray(dist, dtype=np.float32)
            nn = np.asarray(nn, dtype=np.int64)
            # Strong inverse-distance weights emphasize nearby splat, avoid overly blurry averages.
            safe_dist = np.maximum(dist, 1e-6)
            # Normalize prior to raising to a power for stability in very large scenes
            rel = safe_dist / safe_dist.min(axis=1, keepdims=True)
            weights = 1.0 / np.power(rel, sharpness)
            weights /= np.maximum(weights.sum(axis=1, keepdims=True), 1e-30)
            nearby = np.asarray(ref_colors[nn], dtype=np.float32)
            sampled_colors = np.sum(nearby * weights[:, :, None], axis=1)
            del nearby, weights, dist, nn
        image_flat[tex_ids] = np.rint(np.clip(sampled_colors, 0.0, 1.0) * 255.0).astype(np.uint8)
        filled_flat[tex_ids] = True
        baked_pixels += len(tex_ids)
        pending_xyz.clear()
        pending_idx.clear()
        in_batch = 0

    for fi, (indices, face_uvs) in enumerate(zip(uvfaces, uvs[uvfaces])):
        # Project UV triangle to atlas, flip V to PIL image coords.
        xy = np.empty((3, 2), dtype=np.float32)
        xy[:, 0] = face_uvs[:, 0] * (size - 1)
        xy[:, 1] = (1.0 - face_uvs[:, 1]) * (size - 1)
        lo = np.floor(xy.min(axis=0)).astype(np.int32)
        hi = np.ceil(xy.max(axis=0)).astype(np.int32)
        x0, y0 = max(0, int(lo[0])), max(0, int(lo[1]))
        x1, y1 = min(size-1, int(hi[0])), min(size-1, int(hi[1]))
        if x1 < x0 or y1 < y0:
            continue
        ab = xy[1] - xy[0]
        ac = xy[2] - xy[0]
        det = float(ab[0]*ac[1] - ab[1]*ac[0])
        if abs(det) < 1e-7:
            continue
        v0, v1, v2 = uvverts[indices]
        w = x1 - x0 + 1
        # Chunk giant UV faces into small strips, avoid huge temporary float arrays.
        max_rows = max(1, min(y1-y0+1, pixel_batch // max(1, w)))
        for ys in range(y0, y1+1, max_rows):
            ye = min(y1, ys + max_rows-1)
            yy, xx = np.mgrid[ys:ye+1, x0:x1+1]
            px = xx.astype(np.float32) + 0.5 - xy[0, 0]
            py = yy.astype(np.float32) + 0.5 - xy[0, 1]
            b = (px * ac[1] - py * ac[0]) / det
            c = (ab[0] * py - ab[1] * px) / det
            inside = (b >= -0.0001) & (c >= -0.0001) & (b+c <= 1.0001)
            if not inside.any():
                continue
            fx = xx[inside].reshape(-1)
            fy = yy[inside].reshape(-1)
            bb = b[inside].astype(np.float32, copy=False)
            cc = c[inside].astype(np.float32, copy=False)
            aa = 1.0 - bb - cc
            query = (aa[:, None] * v0 + bb[:, None] * v1 + cc[:, None] * v2).astype(np.float32)
            tex_flat = (fy.astype(np.int64) * size + fx.astype(np.int64))
            pending_xyz.append(query)
            pending_idx.append(tex_flat)
            in_batch += len(tex_flat)
            if in_batch >= pixel_batch:
                flush_batch()
        if fi % progress_every == 0 and fi > 0:
            log(f'  UV baked {fi:,}/{face_count:,} faces; {baked_pixels:,} texel samples')
    flush_batch()

    if not filled.any():
        raise RuntimeError('UV bake produced no pixels. Check UV atlas or mesh.')

    log('Dilation of chart borders (avoids black seams) ...')
    # Pad UV islands by 4 texels. Work with views and masks, no float-color full image.
    for _ in range(4):
        changed = False
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            sy0 = max(0, -dy); sy1 = size - max(0, dy)
            sx0 = max(0, -dx); sx1 = size - max(0, dx)
            dy0 = max(0, dy); dy1 = size - max(0, -dy)
            dx0 = max(0, dx); dx1 = size - max(0, -dx)
            src_mask = filled[sy0:sy1, sx0:sx1]
            dst_mask = filled[dy0:dy1, dx0:dx1]
            dst_img = image[dy0:dy1, dx0:dx1]
            src_img = image[sy0:sy1, sx0:sx1]
            overwrite = src_mask & ~dst_mask
            if overwrite.any():
                dst_img[overwrite] = src_img[overwrite]
                dst_mask[overwrite] = True
                changed = True
        if not changed:
            break
    return uvverts, uvfaces, uvs, Image.fromarray(image, mode='RGB'), baked_pixels


def main():
    p = argparse.ArgumentParser(description='Gaussian PLY -> textured GLB with true 8K UV atlas and dense-source color baking')
    p.add_argument('input', type=Path, help='Original Gaussian Splat PLY (binary little endian)')
    p.add_argument('--out', type=Path, default=None)
    p.add_argument('--reuse-existing', action='store_true',
                   help='Use the mesh from the v1 GLB beside source PLY; only REBAKE colors at 8K. Recommended.')
    p.add_argument('--reuse-glb', type=Path, default=None,
                   help='Path of an existing GLB to rebake, without reconstructing geometry')
    p.add_argument('--geometry-points', type=int, default=320000)
    p.add_argument('--reduce-percent', type=int, choices=[0,20,40,60,80], default=None, help='Reduce raw reconstructed triangle count by 0/20/40/60/80 percent, subject to safety cap')
    p.add_argument('--profile-name', default='legacy', help='Name recorded in report (standard/detail/ultra)')
    p.add_argument('--color-points', type=int, default=1600000,
                   help='Independent DENSE sample for 8K color. Bigger = finer source detail.')
    p.add_argument('--target-faces', type=int, default=220000, help='Absolute safety maximum triangles; actual output may be less')
    p.add_argument('--depth', type=int, default=9)
    p.add_argument('--texture', type=int, choices=[2048,4096,8192], default=8192)
    p.add_argument('--tiles', type=int, choices=[1,2], default=1,
                   help='1 = one 8K atlas; 2 = four 8K atlases across XY of world')
    p.add_argument('--color-neighbors', type=int, choices=[1,3,4], default=3)
    p.add_argument('--sharpness', type=float, default=4.0)
    p.add_argument('--uv-padding', type=int, default=12)
    p.add_argument('--opacity-min', type=float, default=0.10)
    p.add_argument('--trim', type=float, default=0.012)
    p.add_argument('--normals-k', type=int, default=24)
    p.add_argument('--seed', type=int, default=431)
    args = p.parse_args()
    if not args.input.is_file(): p.error('PLY file not found: '+str(args.input))
    if not 200 <= args.geometry_points <= 850000: p.error('geometry-points must be 200..850000')
    if not 200 <= args.color_points <= 4000000: p.error('color-points must be 200..4000000')
    if not 100 <= args.target_faces <= 1600000: p.error('target-faces must be 100..1600000')
    if not 6 <= args.depth <= 10: p.error('depth must be 6..10')
    if not 0 <= args.opacity_min < 1.0: p.error('opacity-min must be in [0,1)')
    if not 0 <= args.trim < 0.2: p.error('trim must be in [0,0.2)')
    if not 1 <= args.uv_padding <= 64: p.error('uv-padding 1..64')
    if not 1 <= args.sharpness <= 10: p.error('sharpness 1..10')

    outdir = args.out or (args.input.parent / (args.input.stem + '_SPLAT2MESH_HQ'))
    outdir.mkdir(parents=True, exist_ok=True)
    log('Input: ', args.input)
    log('Output:', outdir)
    log('Mode:', args.texture, 'texture; tiles=', args.tiles,
        'geometry sample=', args.geometry_points, 'color sample=', args.color_points)
    raw = read_ply_mmap(args.input)
    full_count = len(raw)
    log('Source Gaussians:', full_count)
    reuse_path = args.reuse_glb
    if args.reuse_existing and reuse_path is None:
        reuse_path = args.input.parent / (args.input.stem + '_LOWPOLY') / (args.input.stem + '_LOWPOLY_TEXTURED.glb')
    if reuse_path is not None:
        if not reuse_path.is_file():
            raise FileNotFoundError(f'Existing GLB not found: {reuse_path}. Check location of old v1 output.')
        log('REBAKE MODE: using EXISTING geometry from:', reuse_path)
        base_mesh = trimesh.load(str(reuse_path), file_type='glb', force='mesh', process=False)
        verts = np.asarray(base_mesh.vertices, dtype=np.float32).copy()
        faces = np.asarray(base_mesh.faces, dtype=np.int32).copy()
        if len(faces) == 0:
            raise ValueError('Existing GLB contains no mesh triangles')
        del base_mesh
        log('Original geometry preserved:', len(verts), 'vertices,', len(faces), 'triangles')
    else:
        log('REBUILD MODE: creating NEW geometry from original PLY')
        points, geom_colors, note = to_points_and_colors(raw, args.geometry_points, args.opacity_min, args.seed)
        log('Geometry points:', len(points))
    ref_points, ref_colors, ref_note = to_points_and_colors(raw, args.color_points, args.opacity_min, args.seed + 981)
    log('Color points:', len(ref_points))
    del raw
    gc.collect()

    if reuse_path is None:
        verts, faces, raw_face_count = reconstruction(points, geom_colors, args.depth, args.target_faces, args.trim, args.normals_k, args.reduce_percent)
        log('Reconstructed mesh:', len(verts), 'vertices and', len(faces), 'triangles')
        del points, geom_colors
        gc.collect()

    log('Building spatial color index...')
    tree = cKDTree(np.ascontiguousarray(ref_points, dtype=np.float32))
    scene = trimesh.Scene()
    tile_reports=[]
    for tile_id, tile_faces in groups_by_xy_tiles(verts, faces, args.tiles):
        v, f = compact_vertices(verts, tile_faces)
        log(f'--- Tile {tile_id + 1}/{args.tiles**2}: {len(f):,} triangles; UV+color bake ---')
        uvv, uvf, uv, texture, samples = bake_hq(
            v, f, tree, ref_colors, args.texture, args.uv_padding,
            args.color_neighbors, args.sharpness)
        tag = '8K' if args.texture == 8192 else f'{args.texture}px'
        tile_suffix = f'_tile_{tile_id+1:02d}' if args.tiles > 1 else ''
        texture_path = outdir / f'{args.input.stem}{tile_suffix}_{tag}_BaseColor.png'
        texture.save(texture_path, format='PNG', compress_level=3)
        log('Texture PNG:', texture_path)
        mat = trimesh.visual.material.PBRMaterial(
            name='SplatBaseColor'+tile_suffix,
            baseColorTexture=texture,
            baseColorFactor=[255, 255, 255, 255],
            metallicFactor=0.0, roughnessFactor=1.0)
        mesh = trimesh.Trimesh(vertices=uvv, faces=uvf,
            visual=trimesh.visual.texture.TextureVisuals(uv=uv, material=mat),
            process=False)
        scene.add_geometry(mesh, node_name=f'SplatHQ_{tile_id:02d}')
        tile_reports.append({'tile':tile_id,'triangles':len(uvf),
            'texture':str(texture_path),'sampled_texels':samples})
        del uvv, uvf, uv, texture, mesh, mat
        gc.collect()

    suffix = '_4x8K' if args.tiles == 2 and args.texture == 8192 else f'_{args.texture}Texture'
    if reuse_path is not None:
        suffix = '_REBAKED' + suffix
    glb_path = outdir / (args.input.stem + '_LOWPOLY_HQ' + suffix + '.glb')
    log('Writing final GLB:', glb_path)
    scene.export(str(glb_path), file_type='glb')

    report = {
      'source_file': str(args.input),
      'source_gaussians': full_count,
      'geometry_sample_points': 0 if reuse_path is not None else args.geometry_points,
      'geometry_reused_from': str(reuse_path) if reuse_path is not None else None,
      'color_sample_points': len(ref_points),
      'triangles_total': int(len(faces)),
      'texture_resolution_each': int(args.texture),
      'requested_tiles_xy': int(args.tiles),
      'color_source': ref_note,
      'tiles': tile_reports,
      'glb': str(glb_path),
      'limitations': 'Uses static SH degree-0 RGB from Gaussian splat. Not view-dependent SH, opacity compositing, true radiance-field rendering, or original photo reprojection. A texture 8K does NOT recreate details missing from low-poly geometry or omitted source samples.',
      'settings': {k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()}
    }
    with (outdir / ('REPORT_HQ_REBAKE.json' if reuse_path is not None else 'REPORT_HQ_REBUILD.json')).open('w',encoding='utf-8') as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    log('SUCCESS:', glb_path)
    log('IMPORTANT: 8K is output texture resolution, not a guarantee of pixel-identical Gaussian splat appearance.')


if __name__ == '__main__':
    try:
        main()
    except Exception as ex:
        import traceback
        traceback.print_exc()
        log('ERROR:', ex)
        sys.exit(1)
