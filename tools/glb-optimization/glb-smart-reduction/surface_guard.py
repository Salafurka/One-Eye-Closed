"""Approximate visual-coverage check for large GLB geometry.

Purpose: avoid rejecting unchanged geometry merely because raw and gltfpack
serialize vertices differently. Compares samples of world-space surfaces.

Not a proof of watertightness: small cracks and missing small components
may evade random sampling. GLBs may already have millions of open edges.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

from glb_core import GlbError, read_glb_index

COMPONENT_DTYPES = {
  5120:np.dtype('<i1'), 5121:np.dtype('<u1'),
  5122:np.dtype('<i2'), 5123:np.dtype('<u2'),
  5125:np.dtype('<u4'), 5126:np.dtype('<f4'),
}
COMPS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}


def accessor_view(gltf, idx, mm, bin_offset):
    acc = gltf['accessors'][idx]
    if acc.get('sparse'):
        raise GlbError('Sparse accessors are not supported by surface validation')
    if 'bufferView' not in acc:
        raise GlbError('Accessor without bufferView is not supported')
    view = gltf['bufferViews'][acc['bufferView']]
    if view.get('buffer',0)!=0:
        raise GlbError('External buffer is not supported')
    dt=COMPONENT_DTYPES.get(acc['componentType'])
    if dt is None: raise GlbError(f'Unknown component type {acc["componentType"]}')
    comp=COMPS[acc['type']]
    count=int(acc['count'])
    stride=int(view.get('byteStride', dt.itemsize * comp))
    if stride<dt.itemsize*comp: raise GlbError('Invalid accessor stride')
    offset=bin_offset+int(view.get('byteOffset',0))+int(acc.get('byteOffset',0))
    if offset+(count-1)*stride+comp*dt.itemsize>len(mm):
        raise GlbError('Accessor outside GLB bounds')
    arr=np.ndarray((count,comp), dtype=dt, buffer=mm,
                   offset=offset, strides=(stride, dt.itemsize))
    return arr,acc


def _transform(node):
    if 'matrix' in node:
        return np.asarray(node['matrix'],dtype=np.float64).reshape((4,4),order='F')
    T=np.eye(4); T[:3,3]=node.get('translation',[0,0,0])
    S=np.diag([*node.get('scale',[1,1,1]),1.0])
    x,y,z,w=node.get('rotation',[0,0,0,1])
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0],
               [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0],
               [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0],
               [0,0,0,1]],dtype=np.float64)
    return T@R@S


def instances(gltf):
    nodes=gltf.get('nodes',[])
    scenes=gltf.get('scenes',[])
    scene_id=gltf.get('scene',0)
    if not scenes:
        # gltf without scenes: default untransformed mesh
        return [(i,np.eye(4)) for i in range(len(gltf.get('meshes',[])))]
    roots=scenes[scene_id].get('nodes',[])
    result=[]
    seen=set()
    def traverse(ix,mat,depth=0):
        if depth>1000: raise GlbError('Node tree too deep')
        if ix<0 or ix>=len(nodes): raise GlbError('Invalid node index')
        node=nodes[ix]
        M=mat@_transform(node)
        if 'mesh' in node:
            result.append((node['mesh'],M))
        for c in node.get('children',[]): traverse(c,M,depth+1)
    for i in roots: traverse(i,np.eye(4))
    return result


def _position(arr,acc,indices):
    coords=np.asarray(arr[indices], dtype=np.float64)
    if acc.get('normalized'):
        typ=acc['componentType']
        if typ==5121: coords/=255.0
        elif typ==5123: coords/=65535.0
        elif typ==5120: coords=np.maximum(coords/127.0,-1)
        elif typ==5122: coords=np.maximum(coords/32767.0,-1)
        # leave other formats as raw
    return coords[:,:3]


def draw_samples(info, count=60000, seed=31):
    """Sample triangle interiors, including thin/isolated faces, without loading mesh.

    Draw triangles approximately uniformly across triangle indices. It does not
    weight by surface area: this helps detect vanished micro-patches of mesh.
    """
    gltf=info['data']; pos=[]; counts=[]; total=0
    inst=instances(gltf)
    for mesh_ix,M in inst:
        mesh=gltf['meshes'][mesh_ix]
        for p in mesh.get('primitives',[]):
            if p.get('mode',4)!=4: continue
            if 'POSITION' not in p.get('attributes',{}): continue
            acc= gtf_acc=gltf['accessors'][p['indices']] if 'indices' in p else gltf['accessors'][p['attributes']['POSITION']]
            n=int(acc['count'])//3
            if n<=0: continue
            pos.append((p,M,n)); counts.append(n); total+=n
    if total<=0: raise GlbError('No mesh triangles found')
    rng=np.random.default_rng(seed)
    # independent sample draws across primitive, at least one sample per prim
    draws=rng.multinomial(max(count-len(pos),1),np.array(counts,dtype=float)/total)+1
    sampled=[]
    mm=np.memmap(info['path'], mode='r', dtype=np.uint8)
    try:
        for (p,M,n),k in zip(pos,draws):
            tri_ids=rng.integers(0,n,size=int(k),endpoint=False,dtype=np.int64)
            pa,paacc=accessor_view(gltf,p['attributes']['POSITION'],mm,info['bin_offset'])
            if 'indices' in p:
                idxarr,_=accessor_view(gltf,p['indices'],mm,info['bin_offset'])
                ids=np.asarray(idxarr[(tri_ids[:,None]*3+np.arange(3)).reshape(-1),0],dtype=np.int64).reshape(-1,3)
            else:
                ids=tri_ids[:,None]*3+np.arange(3)
            if ids.max(initial=0)>=len(pa): raise GlbError('Invalid triangle index')
            vertices=_position(pa,paacc,ids.reshape(-1)).reshape(-1,3,3)
            # deterministic random point INSIDE triangle
            t=rng.random((len(vertices),2))
            t[:,0]=np.sqrt(t[:,0])
            w0=1-t[:,0]; w1=t[:,0]*(1-t[:,1]); w2=t[:,0]*t[:,1]
            pts=(vertices[:,0,:]*w0[:,None]+vertices[:,1,:]*w1[:,None]+vertices[:,2,:]*w2[:,None])
            pts=pts @ M[:3,:3].T + M[:3,3]
            sampled.append(pts.astype(np.float32))
    finally:
        del mm
    out=np.concatenate(sampled,axis=0)
    if not np.isfinite(out).all(): raise GlbError('Non-finite vertex coordinates')
    return out


def compare_surface(source_points, candidate_points, *, base_reference=None):
    """Bidirectional spatial coverage, probabilistic not watertightness proof."""
    mn=source_points.min(axis=0); mx=source_points.max(axis=0)
    diag=float(np.linalg.norm(mx-mn))
    if diag<=1e-9: raise GlbError('Degenerate scene bbox')
    cs=np.asarray(candidate_points,dtype=np.float32)
    src=np.asarray(source_points,dtype=np.float32)
    mn2=cs.min(axis=0); mx2=cs.max(axis=0)
    bbox_error=float(max(np.abs(mn2-mn).max(),np.abs(mx2-mx).max())/diag)
    # distances are approximate due sparse random sampling
    t_src=cKDTree(src); t_dst=cKDTree(cs)
    fwd=t_dst.query(src,k=1,workers=2)[0]
    bwd=t_src.query(cs,k=1,workers=2)[0]
    f=np.percentile(fwd,[50,95,99]); b=np.percentile(bwd,[50,95,99])
    stats={'scene_diagonal':diag,'bbox_error_ratio':bbox_error,
           'source_to_output_p50_p95_p99':[float(v) for v in f],
           'output_to_source_p50_p95_p99':[float(v) for v in b]}
    if base_reference is None:
        return True, stats, 'reference'
    # sampled baseline distance is nonzero even for identical geometry.
    # Protect coverage regression beyond baseline sampling noise.
    ref_f=np.asarray(base_reference['source_to_output_p50_p95_p99'])
    ref_b=np.asarray(base_reference['output_to_source_p50_p95_p99'])
    # bbox error may arise from random samples; use lenient 2% diag threshold.
    ok=(bbox_error <= max(0.017,float(base_reference['bbox_error_ratio'])*1.7+0.005)
        and f[1]<=ref_f[1]*1.6+diag*0.0015
        and f[2]<=ref_f[2]*1.65+diag*0.004
        and b[1]<=ref_b[1]*1.7+diag*0.0015
        and b[2]<=ref_b[2]*1.75+diag*0.004)
    return bool(ok),stats,('surface coverage acceptable (sampled, not proof)' if ok else 'surface deviation exceeds sampling thresholds')
