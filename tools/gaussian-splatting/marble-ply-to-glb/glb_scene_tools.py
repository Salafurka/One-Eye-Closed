from __future__ import annotations
import json, struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation


def _read_glb(path: Path):
    with path.open('rb') as f:
        magic, version, total = struct.unpack('<III', f.read(12))
        if magic != 0x46546C67 or version != 2:
            raise ValueError(f'Invalid GLB: {path}')
        jl, jt = struct.unpack('<II', f.read(8)); j = json.loads(f.read(jl).rstrip(b' \x00'))
        bl, bt = struct.unpack('<II', f.read(8)); binary = f.read(bl)
    return j, binary


def _write_glb(path: Path, doc, binary: bytes):
    j = json.dumps(doc, separators=(',', ':')).encode('utf-8'); j += b' ' * ((-len(j)) % 4)
    binary = binary + b'\x00' * ((-len(binary)) % 4)
    total = 12 + 8 + len(j) + 8 + len(binary)
    if total >= 2**32:
        raise ValueError('GLB exceeds 4 GiB')
    with path.open('wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack('<II', len(binary), 0x004E4942)); f.write(binary)


def inverse_marble_matrix(transform):
    t = np.asarray(transform.get('translation', [0,0,0]), dtype=float)
    s = float(transform.get('scale', 1.0))
    q = np.asarray(transform.get('quaternion', [0,0,0,1]), dtype=float)
    if s == 0: raise ValueError('Marble scale cannot be zero')
    r = Rotation.from_quat(q).as_matrix()
    m = np.eye(4); m[:3,:3] = r * s; m[:3,3] = t
    return np.linalg.inv(m)


def wrap_with_matrix(src: Path, dst: Path, matrix, metadata=None):
    doc, binary = _read_glb(src)
    scene_index = int(doc.get('scene', 0))
    roots = list(doc['scenes'][scene_index].get('nodes', []))
    root_idx = len(doc.setdefault('nodes', []))
    doc['nodes'].append({
        'name': 'Marble inverse scene transform',
        'matrix': np.asarray(matrix, dtype=float).T.reshape(-1).tolist(),
        'children': roots
    })
    doc['scenes'][scene_index]['nodes'] = [root_idx]
    if metadata:
        doc.setdefault('extras', {})['marble_package_alignment'] = metadata
    _write_glb(dst, doc, binary)


def combine_glbs(paths, output: Path):
    # General GLB merge that preserves node transforms/children.
    result = {
        'asset': {'version':'2.0','generator':'Marble ZIP + Gaussian PLY Converter'},
        'scene': 0, 'scenes':[{'nodes':[]}], 'nodes':[], 'meshes':[], 'accessors':[],
        'bufferViews':[], 'buffers':[], 'materials':[], 'textures':[], 'images':[], 'samplers':[]
    }
    chunks=[]; total_binary=0; ext_used=set()
    for path in paths:
        d, binary = _read_glb(path)
        offsets={k:len(result[k]) for k in ['nodes','meshes','accessors','bufferViews','materials','textures','images','samplers']}
        for v in d.get('bufferViews',[]):
            v=dict(v); v['buffer']=0; v['byteOffset']=v.get('byteOffset',0)+total_binary; result['bufferViews'].append(v)
        for a in d.get('accessors',[]):
            a=dict(a)
            if 'bufferView' in a: a['bufferView'] += offsets['bufferViews']
            result['accessors'].append(a)
        for im in d.get('images',[]):
            im=dict(im)
            if 'bufferView' in im: im['bufferView'] += offsets['bufferViews']
            result['images'].append(im)
        for smp in d.get('samplers',[]): result['samplers'].append(dict(smp))
        for tex in d.get('textures',[]):
            tex=dict(tex)
            if 'source' in tex: tex['source'] += offsets['images']
            if 'sampler' in tex: tex['sampler'] += offsets['samplers']
            result['textures'].append(tex)
        for mat in d.get('materials',[]):
            mat=json.loads(json.dumps(mat))
            pbr=mat.get('pbrMetallicRoughness',{})
            if 'baseColorTexture' in pbr: pbr['baseColorTexture']['index'] += offsets['textures']
            result['materials'].append(mat)
        for mesh in d.get('meshes',[]):
            mesh=json.loads(json.dumps(mesh))
            for prim in mesh.get('primitives',[]):
                if 'indices' in prim: prim['indices'] += offsets['accessors']
                if 'material' in prim: prim['material'] += offsets['materials']
                prim['attributes']={k:v+offsets['accessors'] for k,v in prim.get('attributes',{}).items()}
            result['meshes'].append(mesh)
        for node in d.get('nodes',[]):
            node=json.loads(json.dumps(node))
            if 'mesh' in node: node['mesh'] += offsets['meshes']
            if 'children' in node: node['children']=[x+offsets['nodes'] for x in node['children']]
            result['nodes'].append(node)
        si=int(d.get('scene',0))
        result['scenes'][0]['nodes'].extend(n+offsets['nodes'] for n in d.get('scenes',[{}])[si].get('nodes',[]))
        ext_used.update(d.get('extensionsUsed',[]))
        chunks.append(binary); total_binary += len(binary)
    result['buffers']=[{'byteLength':total_binary}]
    if ext_used: result['extensionsUsed']=sorted(ext_used)
    _write_glb(output, result, b''.join(chunks))
