"""CPU Gaussian rasterization, expected-depth TSDF and view-based texture baking.
Experimental: expected Gaussian depth is not a ground-truth surface measurement.
"""
import math
import numpy as np
from numba import njit
import open3d as o3d

@njit(cache=True)
def _splat(order,mu,inv,radius,z,rgb,opacity,width,height):
    color=np.zeros((height,width,3),np.float32)
    depth=np.zeros((height,width),np.float32)
    alpha=np.zeros((height,width),np.float32)
    for ii in range(len(order)):
        i=order[ii];u,v=mu[i];r=radius[i]
        x0=max(0,int(math.floor(u-r)));x1=min(width-1,int(math.ceil(u+r)))
        y0=max(0,int(math.floor(v-r)));y1=min(height-1,int(math.ceil(v+r)))
        a,b,c=inv[i]
        for y in range(y0,y1+1):
            dy=y+.5-v
            for x in range(x0,x1+1):
                dx=x+.5-u;power=-.5*(a*dx*dx+2*b*dx*dy+c*dy*dy)
                if power>0:continue
                weight=min(.99,opacity[i]*math.exp(power))
                if weight<1/255:continue
                one=1-weight
                for ch in range(3):color[y,x,ch]=rgb[i,ch]*weight+color[y,x,ch]*one
                depth[y,x]=z[i]*weight+depth[y,x]*one
                alpha[y,x]=weight+alpha[y,x]*one
    for y in range(height):
        for x in range(width):
            if alpha[y,x]>1e-6:depth[y,x]/=alpha[y,x]
    return color,depth,alpha

def camera(eye,target,up=(0,1,0)):
    eye=np.asarray(eye,dtype=np.float32);fwd=np.asarray(target,dtype=np.float32)-eye;fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,np.asarray(up,dtype=np.float32));right/=np.linalg.norm(right)
    down=np.cross(fwd,right)
    rotation=np.stack([right,down,fwd]);view=np.eye(4,dtype=np.float64);view[:3,:3]=rotation;view[:3,3]=-rotation@eye
    return view

class GaussianRenderer:
    def __init__(self,data):
        self.xyz=data[:,:3];self.rgb=data[:,10:13];self.opacity=data[:,13]
        q=data[:,6:10].copy();q/=np.linalg.norm(q,axis=1)[:,None];w,x,y,z=q.T
        r=np.stack([np.column_stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)]),np.column_stack([2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)]),np.column_stack([2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)])],axis=1)
        scaled=r*np.exp(data[:,3:6])[:,None,:]
        self.cov=scaled@scaled.transpose(0,2,1)
    def render(self,view,width=768,height=768,fov=75,near=.05):
        f=width/(2*np.tan(np.deg2rad(fov/2)))
        rotation=view[:3,:3].astype('f4');position=self.xyz@rotation.T+view[:3,3].astype('f4')
        valid=position[:,2]>near
        # Keep Gaussian means a generous margin beyond the viewport.
        limit=np.tan(np.deg2rad(fov/2))*2.5
        valid&=(np.abs(position[:,0])<position[:,2]*limit)&(np.abs(position[:,1])<position[:,2]*limit)
        ids=np.flatnonzero(valid);p=position[ids];z=p[:,2]
        cov=rotation@self.cov[ids]@rotation.T
        x=p[:,0]/z;y=p[:,1]/z;k=f/z
        a=k*k*(cov[:,0,0]-2*x*cov[:,0,2]+x*x*cov[:,2,2])+.3
        b=k*k*(cov[:,0,1]-y*cov[:,0,2]-x*cov[:,1,2]+x*y*cov[:,2,2])
        c=k*k*(cov[:,1,1]-2*y*cov[:,1,2]+y*y*cov[:,2,2])+.3
        eigen=.5*(a+c+np.sqrt(np.maximum(0,(a-c)**2+4*b*b)))
        radius=3*np.sqrt(np.maximum(eigen,1e-10));mu=np.column_stack([f*x+width/2,f*y+height/2])
        det=a*c-b*b
        ok=(det>1e-10)&(mu[:,0]+radius>=0)&(mu[:,0]-radius<width)&(mu[:,1]+radius>=0)&(mu[:,1]-radius<height)
        ids=ids[ok];mu=mu[ok].astype('f4');radius=radius[ok].astype('f4');z=z[ok].astype('f4');det=det[ok]
        inv=np.column_stack([c[ok]/det,-b[ok]/det,a[ok]/det]).astype('f4')
        order=np.argsort(-z)
        color,depth,alpha=_splat(order,mu,inv,radius,z,self.rgb[ids].copy(),self.opacity[ids].copy(),width,height)
        return color,depth,alpha,np.array([[f,0,width/2],[0,f,height/2],[0,0,1]],dtype=np.float64)

def auto_cameras(data,grid=3,yaws=6):
    xyz=data[:,:3];lo,hi=np.quantile(xyz,[.01,.99],axis=0);span=float(max(hi[0]-lo[0],hi[2]-lo[2]))
    # Infer dominant horizontal surface (often floor) and choose an eye level
    # above it. Override --eye-y for scenes with unusual orientation/layout.
    h,e=np.histogram(xyz[:,1],bins=160);floor=float((e[np.argmax(h)]+e[np.argmax(h)+1])/2)
    eye_y=floor+span*.045
    views=[]
    floorpts=xyz[np.abs(xyz[:,1]-floor)<span*.025]
    from scipy.spatial import cKDTree
    floor_tree=cKDTree(floorpts[:,[0,2]])
    eyes=[]
    for x in np.linspace(lo[0]+span*.2,hi[0]-span*.2,grid):
        for z in np.linspace(lo[2]+span*.2,hi[2]-span*.2,grid):
            _,idx=floor_tree.query([x,z]);base=floorpts[idx];eyes.append(np.array([base[0],eye_y,base[2]],dtype='f4'))
    for eye in eyes:
        for yaw in np.linspace(0,2*np.pi,yaws,endpoint=False):
            direction=np.array([np.cos(yaw),-.2,np.sin(yaw)],dtype='f4')
            views.append(camera(eye,eye+direction))
    center=np.median(xyz,axis=0)
    for yaw in np.linspace(0,2*np.pi,12,endpoint=False):
        eye=center+span*np.array([.65*np.cos(yaw),.4,.65*np.sin(yaw)])
        views.append(camera(eye,center))
    return views,span,eye_y

def reconstruct_views(data,args,log):
    from mesh_assets import ColorField
    views,span,eye_y=auto_cameras(data,args.camera_grid,args.yaws)
    if args.eye_y is not None:
        for i in range(len(views)-12):
            v=views[i];eye=-v[:3,:3].T@v[:3,3];eye[1]=args.eye_y;v[:3,3]=-v[:3,:3]@eye
    voxel=args.voxel if args.voxel else span/args.voxel_resolution
    log(f'Multiview: {len(views)} cameras, eye Y ~{args.eye_y if args.eye_y is not None else eye_y:.3f}, voxel {voxel:.5f}.')
    renderer=GaussianRenderer(data)
    volume=o3d.pipelines.integration.ScalableTSDFVolume(voxel_length=voxel,sdf_trunc=voxel*4,color_type=o3d.pipelines.integration.TSDFVolumeColorType.RGB8)
    records=[]
    for i,view in enumerate(views):
        rgb,depth,alpha,k=renderer.render(view,args.render_size,args.render_size)
        # Ignore translucent pixels and depth discontinuities; expected depth
        # can otherwise produce false sheets between foreground/background.
        good=(alpha>=.98)&np.isfinite(depth)&(depth>0)
        gradient=np.maximum(np.abs(np.diff(depth,axis=0,prepend=depth[:1])),np.abs(np.diff(depth,axis=1,prepend=depth[:,:1])))
        good&=gradient<max(voxel*8,span*.015)
        filtered=np.where(good,depth,0).astype('f4')
        image=(np.clip(rgb,0,1)*255+.5).astype(np.uint8)
        rgbd=o3d.geometry.RGBDImage.create_from_color_and_depth(o3d.geometry.Image(image),o3d.geometry.Image(filtered),depth_scale=1.,depth_trunc=span*5,convert_rgb_to_intensity=False)
        intrinsic=o3d.camera.PinholeCameraIntrinsic(args.render_size,args.render_size,k[0,0],k[1,1],k[0,2],k[1,2])
        volume.integrate(rgbd,intrinsic,view)
        records.append((view,k,image,filtered))
        if i%5==0 or i==len(views)-1:log(f'Rendered/integrated {i+1}/{len(views)} views.')
    del renderer
    mesh=volume.extract_triangle_mesh();mesh.remove_degenerate_triangles();mesh.remove_duplicated_triangles();mesh.remove_unreferenced_vertices()
    if not len(mesh.triangles):raise ValueError('No TSDF surface. Adjust --eye-y / --voxel or use --method surface.')
    if len(mesh.triangles)>args.faces:mesh=mesh.simplify_quadric_decimation(args.faces)
    mesh.compute_vertex_normals()
    log(f'Multiview surface: {len(mesh.triangles):,} triangles.')
    return mesh,ViewField(records,ColorField(data),voxel)

class ViewField:
    def __init__(self,records,fallback,voxel):self.records=records;self.fallback=fallback;self.voxel=voxel
    def sample(self,xyz):
        xyz=np.asarray(xyz,dtype='f4');best=np.zeros(len(xyz));color=np.zeros((len(xyz),3),dtype='f4')
        for view,k,rgb,depth in self.records:
            p=xyz@view[:3,:3].T+view[:3,3];z=p[:,2];valid=z>.001
            inv=np.where(valid,1/np.maximum(z,1e-7),0)
            u=k[0,0]*p[:,0]*inv+k[0,2]-.5;v=k[1,1]*p[:,1]*inv+k[1,2]-.5
            height,width=depth.shape
            inside=valid&(u>=0)&(u<width-1)&(v>=0)&(v<height-1)
            ids=np.flatnonzero(inside)
            if not len(ids):continue
            x=np.floor(u[ids]).astype(int);y=np.floor(v[ids]).astype(int)
            sampled=depth[y,x]
            error=np.abs(sampled-z[ids]);tol=np.maximum(self.voxel*3,z[ids]*.008)
            score=k[0,0]/z[ids]*np.maximum(0,1-error/tol)
            select=(sampled>0)&(error<tol)&(score>best[ids]);ids=ids[select];x=x[select];y=y[select];score=score[select]
            if not len(ids):continue
            a=(u[ids]-x)[:,None];b=(v[ids]-y)[:,None]
            c=(1-b)*((1-a)*rgb[y,x]+a*rgb[y,x+1])+b*((1-a)*rgb[y+1,x]+a*rgb[y+1,x+1])
            color[ids]=c/255;best[ids]=score
        missing=best==0
        if np.any(missing):color[missing]=self.fallback.sample(xyz[missing])
        return color
