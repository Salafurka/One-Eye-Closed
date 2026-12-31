"""Experimental Gaussian PLY -> real triangle GLB. CPU multiview reconstruction.
No training images required. Does not reproduce Gaussian alpha compositing.
"""
from __future__ import annotations
import argparse, json, math, os, sys, time, zipfile, tempfile, shutil
from contextlib import closing
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.special import expit
import open3d as o3d
from plyfile import PlyData

C0 = 0.28209479177387814

def log(s):
    print(time.strftime('%H:%M:%S'), s, flush=True)

def load_gaussians(path, opacity=0.3):
    log('Reading Gaussian PLY (original is never modified).')
    ply = PlyData.read(str(path), mmap='r')
    v = ply['vertex'].data
    names = v.dtype.names
    required = ['x','y','z','f_dc_0','f_dc_1','f_dc_2','opacity'] + [f'scale_{i}' for i in range(3)] + [f'rot_{i}' for i in range(4)]
    missing = set(required)-set(names)
    if missing: raise ValueError('Not a standard Gaussian PLY; missing: '+', '.join(sorted(missing)))
    result=[]; total=len(v)
    for start in range(0,total,500_000):
        a = v[start:start+500_000]
        xyz=np.column_stack([a[n] for n in ('x','y','z')]).astype('f4')
        scale=np.column_stack([a[f'scale_{i}'] for i in range(3)]).astype('f4')
        q=np.column_stack([a[f'rot_{i}'] for i in range(4)]).astype('f4')
        color=np.column_stack([a[f'f_dc_{i}'] for i in range(3)]).astype('f4')
        alpha=expit(a['opacity']).astype('f4')
        # Infinite opacity logits are legitimate, and become alpha=0 or 1.
        ok=np.isfinite(xyz).all(1)&np.isfinite(scale).all(1)&np.isfinite(q).all(1)&np.isfinite(color).all(1)&np.isfinite(alpha)&(alpha>=opacity)&(np.linalg.norm(q,axis=1)>1e-7)
        aout=np.concatenate([xyz[ok],scale[ok],q[ok],np.clip(.5+C0*color[ok],0,1),alpha[ok,None]],axis=1)
        result.append(aout)
    data=np.concatenate(result) if result else np.empty((0,14),dtype='f4')
    log(f'{len(data):,} / {total:,} splats retained at alpha >= {opacity}.')
    return data, total

def gaussian_normals(data):
    # Rotation is the standard 3DGS quaternion (w,x,y,z). The shortest
    # covariance axis supplies an unoriented surface normal.
    q=data[:,6:10].copy();q/=np.linalg.norm(q,axis=1)[:,None]
    w,x,y,z=q.T
    columns=np.stack([
        np.column_stack([1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)]),
        np.column_stack([2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)]),
        np.column_stack([2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)])],axis=1)
    return columns[np.arange(len(data)),np.argmin(data[:,3:6],axis=1)]

def find_regions(data, distance=0.):
    # Split spatially disconnected worlds to spend the octree resolution
    # on actual geometry rather than the empty space between them.
    xyz=data[::max(1,len(data)//100_000),:3]
    extent=float(np.max(np.ptp(xyz,axis=0)))
    if distance==0: distance=extent*.021
    p=o3d.geometry.PointCloud();xz=xyz.copy();xz[:,1]=0
    p.points=o3d.utility.Vector3dVector(xz)
    p=p.voxel_down_sample(max(distance/5,1e-5))
    seed=np.asarray(p.points)
    labels=np.asarray(p.cluster_dbscan(eps=distance,min_points=3))
    ids,counts=np.unique(labels[labels>=0],return_counts=True)
    keep=ids[counts>=max(20,len(seed)*.01)]
    if not len(keep): return np.zeros(len(data),np.int32),[data[:,:3].mean(0).tolist()]
    valid=np.isin(labels,keep);seed=seed[valid];lab=labels[valid]
    tree=cKDTree(seed[:,[0,2]])
    lookup={int(k):i for i,k in enumerate(keep)}
    remap=np.array([lookup[int(k)] for k in lab],dtype=np.int32)
    region=np.empty(len(data),np.int32)
    for start in range(0,len(data),500_000):
        _,idx=tree.query(data[start:start+500_000,:3][:,[0,2]],workers=-1)
        region[start:start+len(idx)]=remap[idx]
    centers=[np.mean(data[region==i,:3],axis=0).tolist() for i in range(len(keep))]
    log(f'Detected {len(centers)} spatial regions.')
    return region,centers

def make_surface(data,args):
    scales=np.sort(data[:,3:6],axis=1)
    flat=np.exp(scales[:,0]-scales[:,1])
    good=np.flatnonzero(flat<=args.flatness)
    if len(good)<100: raise ValueError('Too few surface-like splats. Increase --flatness.')
    rng=np.random.default_rng(42)
    if len(good)>args.points: good=np.sort(rng.choice(good,args.points,replace=False))
    d=data[good];xyz=d[:,:3].astype('f8');normals=gaussian_normals(d)
    # Orient on a bounded anchor cloud, then propagate signs to full points.
    anchor_idx=np.sort(rng.choice(len(d),min(args.anchors,len(d)),replace=False))
    p=o3d.geometry.PointCloud();p.points=o3d.utility.Vector3dVector(xyz[anchor_idx]);p.normals=o3d.utility.Vector3dVector(normals[anchor_idx])
    log(f'Orienting {len(anchor_idx):,} anchors for {len(d):,} reconstruction points.')
    p.orient_normals_consistent_tangent_plane(24,10.,.5)
    tree=cKDTree(xyz[anchor_idx]);_,idx=tree.query(xyz,workers=args.threads)
    oriented=np.asarray(p.normals)[idx]
    normals[np.sum(normals*oriented,axis=1)<0]*=-1
    p.points=o3d.utility.Vector3dVector(xyz);p.normals=o3d.utility.Vector3dVector(normals)
    log(f'Poisson reconstruction, depth {args.depth}.')
    mesh,density=o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(p,depth=args.depth,scale=1.03,linear_fit=True,n_threads=args.threads)
    density=np.asarray(density)
    mesh.remove_vertices_by_mask(density<np.quantile(density,args.trim))
    # Remove unsupported Poisson sheets. Tolerance follows local splat radius.
    vertices=np.asarray(mesh.vertices);tree=cKDTree(xyz)
    distances,indices=tree.query(vertices,workers=args.threads)
    spacing=tree.query(xyz[::max(1,len(xyz)//10000)],k=2,workers=args.threads)[0][:,1]
    base=max(float(np.median(spacing))*4,1e-5)
    radius=np.exp(np.max(d[:,3:6],axis=1))
    tolerance=np.maximum(base,2*radius[indices])
    mesh.remove_vertices_by_mask(distances>tolerance)
    mesh.remove_degenerate_triangles();mesh.remove_duplicated_triangles();mesh.remove_unreferenced_vertices()
    if not len(mesh.triangles):raise ValueError('No supported mesh remained.')
    if len(mesh.triangles)>args.faces:
        log(f'Decimating {len(mesh.triangles):,} -> {args.faces:,} triangles.')
        mesh=mesh.simplify_quadric_decimation(args.faces)
    mesh.compute_vertex_normals()
    log(f'Surface: {len(mesh.vertices):,} vertices, {len(mesh.triangles):,} triangles.')
    return mesh

def make_parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path,nargs='+',help='1-3 Gaussian PLY files or one ZIP containing 1-3 PLY files')
    p.add_argument('--output',type=Path,default=Path('output'))
    p.add_argument('--preset',choices=['test','high','ultra'],default='high')
    p.add_argument('--regions',default='all',help='all or comma-separated zero-based region IDs')
    p.add_argument('--split-distance',type=float,default=0)
    p.add_argument('--no-split',action='store_true')
    p.add_argument('--opacity',type=float,default=None)
    p.add_argument('--method',choices=['views','surface'],default='views')
    p.add_argument('--render-size',type=int)
    p.add_argument('--camera-grid',type=int,default=3)
    p.add_argument('--yaws',type=int,default=6)
    p.add_argument('--voxel-resolution',type=int)
    p.add_argument('--voxel',type=float,default=0.)
    p.add_argument('--eye-y',type=float,default=None)
    p.add_argument('--bounds',type=float,nargs=6,metavar=('XMIN','YMIN','ZMIN','XMAX','YMAX','ZMAX'),help='Optional world-space crop; useful for detail tests.')
    p.add_argument('--flatness',type=float,default=.35)
    p.add_argument('--points',type=int)
    p.add_argument('--depth',type=int)
    p.add_argument('--faces',type=int)
    p.add_argument('--texture',type=int)
    p.add_argument('--parts',type=int)
    p.add_argument('--anchors',type=int,default=80_000)
    p.add_argument('--trim',type=float,default=.005)
    p.add_argument('--threads',type=int,default=min(8,os.cpu_count() or 4))
    p.add_argument('--geometry-only',action='store_true')
    return p

def configure(args):
    defaults={'test':(180_000,9,350_000,2048,8),'high':(1_200_000,11,2_000_000,2048,32),'ultra':(3_000_000,12,5_000_000,4096,64)}
    for key,val in zip(('points','depth','faces','texture','parts'),defaults[args.preset]):
        if getattr(args,key) is None:setattr(args,key,val)
    if args.render_size is None:args.render_size={'test':512,'high':1024,'ultra':1536}[args.preset]
    if args.voxel_resolution is None:args.voxel_resolution={'test':512,'high':1536,'ultra':2560}[args.preset]
    if args.opacity is None:args.opacity=.02 if args.method=='views' else .3
    if args.render_size<64 or not 1<=args.camera_grid<=8 or not 1<=args.yaws<=24 or args.voxel<0 or args.voxel_resolution<64:raise ValueError('Invalid multiview settings.')
    if not 7<=args.depth<=13:raise ValueError('--depth must be between 7 and 13.')
    if args.points<100 or args.faces<100 or args.anchors<25:raise ValueError('Point, face or anchor budget too small.')
    if args.texture<64 or args.texture>16384 or args.parts<1:raise ValueError('Invalid texture/parts settings.')
    if not 0<=args.opacity<=1 or not 0<args.flatness<=1 or not 0<=args.trim<.5:raise ValueError('Invalid filter parameters.')
    args.output.mkdir(parents=True,exist_ok=True)
    return args

def source_paths(paths):
    suffixes=[path.suffix.lower() for path in paths]
    if suffixes != ['.zip'] and not (1 <= len(paths) <= 3 and all(s == '.ply' for s in suffixes)):
        raise ValueError('Select 1-3 Gaussian PLY files or one ZIP with 1-3 PLY files.')
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    if len({path.resolve() for path in paths}) != len(paths):
        raise ValueError('The same PLY file was selected more than once.')
    if suffixes != ['.zip']:
        for path in paths:
            yield path, path.name
        return
    path=paths[0]
    with zipfile.ZipFile(path) as archive:
        entries=[entry for entry in archive.infolist()
                 if not entry.is_dir() and entry.filename.lower().endswith('.ply')
                 and '__MACOSX' not in Path(entry.filename).parts
                 and not Path(entry.filename).name.startswith('._')]
        if not 1 <= len(entries) <= 3:
            raise ValueError(f'ZIP must contain 1-3 PLY files. Found {len(entries)}.')
        if len({entry.filename for entry in entries}) != len(entries):
            raise ValueError('ZIP contains duplicate PLY entry paths.')
        for entry in entries:
            with tempfile.TemporaryDirectory(prefix='gaussian_mesh_') as temp:
                local=Path(temp)/'source.ply'
                log(f'Unpacking {entry.filename}.')
                with archive.open(entry) as src,local.open('wb') as dst:
                    shutil.copyfileobj(src,dst)
                yield local, entry.filename

def load_sources(paths, opacity):
    arrays=[]
    sources=[]
    with closing(source_paths(paths)) as inputs:
        for path, name in inputs:
            log(f'Input PLY {len(sources)+1}: {name}')
            try:
                data,total=load_gaussians(path,opacity)
            except Exception as exc:
                raise ValueError(f'Could not read Gaussian PLY {name}: {exc}') from exc
            arrays.append(data)
            sources.append({'file':name,'source_splats':total,'retained_splats':len(data)})
    if len(arrays)==1:
        return arrays[0],sources
    log(f'Merging {len(arrays)} PLY files in their original coordinate system.')
    return np.concatenate(arrays,axis=0),sources

def main(args):
    args=configure(args)
    if args.method=='views':
        # Open3D 0.20 on Python 3.13 is supported.
        # Do not block real reconstruction with the old one-frame synthetic
        # TSDF smoke test: that test can legitimately extract an empty mesh
        # even when multi-view TSDF integration works correctly.
        log(f'Using Open3D {o3d.__version__} for multiview TSDF reconstruction.')
    if any(args.output.glob('region_*.glb')) or (args.output/'scene.glb').exists():
        raise FileExistsError('This output folder already contains results. Choose a new --output folder.')
    data,sources=load_sources(args.input,args.opacity)
    total=sum(source['source_splats'] for source in sources)
    if args.bounds is not None:
        lo=np.asarray(args.bounds[:3]);hi=np.asarray(args.bounds[3:])
        if np.any(hi<=lo):raise ValueError('Each maximum bound must exceed its minimum.')
        data=data[np.all((data[:,:3]>=lo)&(data[:,:3]<=hi),axis=1)]
        log(f'Crop retained {len(data):,} splats.')
    if len(data)<100:raise ValueError('Too few valid splats after filtering.')
    if args.no_split: labels=np.zeros(len(data),np.int32);centers=[data[:,:3].mean(0).tolist()]
    else: labels,centers=find_regions(data,args.split_distance)
    method='CPU Gaussian renders + expected-depth TSDF + view-based texture baking' if args.method=='views' else 'Gaussian covariance normals + oriented Poisson + DC color interpolation'
    settings={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()}
    settings['input']=[str(path) for path in args.input]
    report={'source':args.input[0].name,'sources':sources,'centers':centers,'source_splats':total,'retained_splats':len(data),'settings':settings,'method':method,'outputs':[]}
    (args.output/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    chosen=list(range(len(centers))) if args.regions=='all' else [int(i) for i in args.regions.split(',')]
    for i in chosen:
        if i<0 or i>=len(centers):raise ValueError(f'Invalid region {i}; available 0..{len(centers)-1}')
        log(f'Region {i+1}/{len(centers)}')
        d=data[labels==i]
        field=None
        if args.method=='views':
            from multiview import reconstruct_views
            mesh,field=reconstruct_views(d,args,log)
            # A few hundred/thousand triangles from millions of splats means
            # expected-depth TSDF only captured a fragment. Never silently
            # export such a result; fall back to direct Gaussian surface.
            min_reasonable = max(10000, min(args.faces // 50, 100000))
            if len(mesh.triangles) < min_reasonable:
                log(f'TSDF produced only {len(mesh.triangles):,} triangles; falling back to full Gaussian Poisson surface.')
                mesh=make_surface(d,args)
                field=None
        else:
            mesh=make_surface(d,args)
        if len(mesh.triangles) < 10000 and len(d) > 100000:
            raise RuntimeError(f'Reconstruction produced only {len(mesh.triangles):,} triangles from {len(d):,} splats; refusing to export a fragment.')
        from mesh_assets import export_region
        out=args.output/f'region_{i:02d}.glb'
        if out.exists():
            raise FileExistsError(f'{out} already exists. Choose a new --output folder.')
        export_region(mesh,d,args,out,log,field=field)
        report['outputs'].append({'region':i,'file':out.name,'triangles':len(mesh.triangles),'vertices':len(mesh.vertices)})
        (args.output/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if len(chosen)>1 or len(sources)>1:
        from mesh_assets import combine_glbs
        log('Combining regions into scene.glb with original positions.')
        scene=args.output/'scene.glb'
        pending=scene.with_suffix('.glb.tmp')
        try:
            combine_glbs([args.output/f'region_{i:02d}.glb' for i in chosen],pending)
            pending.replace(scene)
        finally:
            pending.unlink(missing_ok=True)
    log('Done. GLB files contain actual triangles with embedded colors/textures.')

if __name__=='__main__':
    main(make_parser().parse_args())
