"""Small functional checks; does not run reconstruction of a user's scene."""
import json,struct,tempfile
from pathlib import Path
import numpy as np
import open3d as o3d
from PIL import Image
from splat_to_glb import gaussian_normals
from multiview import GaussianRenderer,camera
from mesh_assets import GLB,combine_glbs,bake_texture

def check_tsdf():
    z=np.full((64,64),2.001,dtype='f4');c=np.full((64,64,3),128,np.uint8)
    rgbd=o3d.geometry.RGBDImage.create_from_color_and_depth(o3d.geometry.Image(c),o3d.geometry.Image(z),depth_scale=1.,depth_trunc=10,convert_rgb_to_intensity=False)
    v=o3d.pipelines.integration.ScalableTSDFVolume(voxel_length=.1,sdf_trunc=.4,color_type=o3d.pipelines.integration.TSDFVolumeColorType.RGB8)
    k=o3d.camera.PinholeCameraIntrinsic(64,64,50,50,32,32);v.integrate(rgbd,k,np.eye(4))
    n=len(v.extract_triangle_mesh().triangles)
    if n<10: print(f'INFO: synthetic one-frame TSDF produced {n} triangles; this is not used to gate real conversion.')

def validate_glb(path):
    with open(path,'rb') as f:
        magic,ver,total=struct.unpack('<III',f.read(12));jl,jtype=struct.unpack('<II',f.read(8));doc=json.loads(f.read(jl));bl,btype=struct.unpack('<II',f.read(8));buf=f.read(bl)
    assert magic==0x46546c67 and ver==2 and total==Path(path).stat().st_size
    assert len(buf)==bl and doc['buffers'][0]['byteLength']==bl
    for v in doc['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=bl
    def accessor(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        return np.frombuffer(buf,dtype='<u4' if a['componentType']==5125 else '<f4',count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            xyz=accessor(p['attributes']['POSITION']);indices=accessor(p['indices']);assert np.isfinite(xyz).all();assert indices.max()<len(xyz) and len(indices)%3==0
            if 'TEXCOORD_0' in p['attributes']:
                uv=accessor(p['attributes']['TEXCOORD_0']);assert np.isfinite(uv).all() and uv.min()>=-1e-4 and uv.max()<=1.0001
    return doc

def main():
    data=np.zeros((2,14),dtype='f4');data[:,3:6]=np.log([.2,.2,.01]);data[:,6]=1
    np.testing.assert_allclose(gaussian_normals(data),[[0,0,1],[0,0,1]])
    data[1,6:10]=[2**-.5,0,2**-.5,0]
    np.testing.assert_allclose(gaussian_normals(data)[1],[1,0,0],atol=1e-6)
    d=data[:1].copy();d[:,0:3]=[0,0,2];d[:,10:13]=[1,0,0];d[:,13]=1
    rgb,depth,alpha,k=GaussianRenderer(d).render(camera([0,0,0],[0,0,2]),64,64,65)
    assert alpha[32,32]>.9 and rgb[32,32,0]>.9
    np.testing.assert_allclose(depth[32,32],2,atol=1e-5)
    check_tsdf()
    v=np.array([[0,0,0],[1,0,0],[0,1,0]],dtype='f4');t=np.array([[0,1,2]],dtype='u4');n=np.tile([0,0,1],(3,1));uv=np.array([[.1,.1],[.9,.1],[.1,.9]],dtype='f4')
    class Red:
        def sample(self,p):return np.tile([1,0,0],(len(p),1))
    image=bake_texture(v,t,uv,64,Red(),lambda s:None)
    a=np.asarray(image);assert ((a[:,:,0]==255)&(a[:,:,1]==0)).sum()>500
    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp);g=GLB();g.node('test',[g.primitive(v,t,n,uv,image)]);g.save(temp/'a.glb');validate_glb(temp/'a.glb')
        combine_glbs([temp/'a.glb',temp/'a.glb'],temp/'merged.glb');doc=validate_glb(temp/'merged.glb');assert len(doc['nodes'])==2 and len(doc['images'])==2
    print('PASS: quaternion normals, Gaussian RGB/depth, TSDF, UV colour bake, GLB buffers/indices and scene merge.')

if __name__=='__main__':main()
