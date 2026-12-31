"""UV baking and standards-based GLB output; independent of any splat viewer."""
import io,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
import xatlas

class GLB:
    def __init__(self):
        self.data=bytearray()
        self.doc={'asset':{'version':'2.0','generator':'Experimental Gaussian Surface Converter'},'scene':0,'scenes':[{'nodes':[]}], 'nodes':[], 'meshes':[], 'accessors':[], 'bufferViews':[], 'buffers':[], 'materials':[], 'textures':[], 'images':[], 'samplers':[{'magFilter':9729,'minFilter':9729,'wrapS':33071,'wrapT':33071}],'extensionsUsed':['KHR_materials_unlit']}
    def view(self,b,target=None):
        while len(self.data)%4:self.data.append(0)
        v={'buffer':0,'byteOffset':len(self.data),'byteLength':len(b)}
        if target:v['target']=target
        self.data.extend(b);self.doc['bufferViews'].append(v)
        return len(self.doc['bufferViews'])-1
    def accessor(self,a,kind):
        a=np.ascontiguousarray(a,dtype='<u4' if kind=='SCALAR' else '<f4')
        entry={'bufferView':self.view(a.tobytes(),34963 if kind=='SCALAR' else 34962),'componentType':5125 if kind=='SCALAR' else 5126,'count':len(a),'type':kind}
        if kind=='VEC3':entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        self.doc['accessors'].append(entry);return len(self.doc['accessors'])-1
    def primitive(self,xyz,tri,normals,uv=None,image=None,colors=None):
        attrs={'POSITION':self.accessor(xyz,'VEC3'),'NORMAL':self.accessor(normals,'VEC3')}
        if uv is not None:attrs['TEXCOORD_0']=self.accessor(uv,'VEC2')
        if colors is not None:attrs['COLOR_0']=self.accessor(colors,'VEC3')
        pbr={'metallicFactor':0,'roughnessFactor':1}
        if image is not None:
            b=io.BytesIO();image.save(b,format='PNG',compress_level=3)
            self.doc['images'].append({'bufferView':self.view(b.getvalue()),'mimeType':'image/png'})
            self.doc['textures'].append({'sampler':0,'source':len(self.doc['images'])-1})
            pbr['baseColorTexture']={'index':len(self.doc['textures'])-1}
        mat={'pbrMetallicRoughness':pbr,'doubleSided':True,'extensions':{'KHR_materials_unlit':{}}}
        self.doc['materials'].append(mat)
        return {'attributes':attrs,'indices':self.accessor(tri.reshape(-1),'SCALAR'),'material':len(self.doc['materials'])-1,'mode':4}
    def node(self,name,primitives):
        self.doc['meshes'].append({'name':name,'primitives':primitives})
        self.doc['nodes'].append({'name':name,'mesh':len(self.doc['meshes'])-1})
        self.doc['scenes'][0]['nodes'].append(len(self.doc['nodes'])-1)
    def save(self,path):
        while len(self.data)%4:self.data.append(0)
        self.doc['buffers']=[{'byteLength':len(self.data)}]
        j=json.dumps(self.doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
        total=12+8+len(j)+8+len(self.data)
        if total>=2**32:raise ValueError('GLB exceeds 4 GiB. Export smaller regions separately.')
        with open(path,'wb') as f:
            f.write(struct.pack('<III',0x46546c67,2,total));f.write(struct.pack('<II',len(j),0x4e4f534a));f.write(j);f.write(struct.pack('<II',len(self.data),0x004e4942));f.write(self.data)

def partition_faces(xyz,tri,count):
    groups=[np.arange(len(tri))];centers=xyz[tri].mean(1)
    while len(groups)<count:
        i=int(np.argmax([len(g) for g in groups]));g=groups.pop(i)
        if len(g)<256:groups.append(g);break
        c=centers[g];axis=np.argmax(np.ptp(c,axis=0));order=np.argsort(c[:,axis],kind='stable');mid=len(order)//2
        groups.extend((g[order[:mid]],g[order[mid:]]))
    return groups

class ColorField:
    def __init__(self,data,neighbors=3):
        self.xyz=data[:,:3];self.color=data[:,10:13];self.alpha=data[:,13];self.tree=cKDTree(self.xyz);self.neighbors=min(neighbors,len(data))
    def sample(self,xyz):
        # Local colour interpolation from original DC coefficients, without
        # any low-resolution intermediate vertex-colour mesh.
        dist,ids=self.tree.query(xyz,k=self.neighbors,workers=-1)
        if self.neighbors==1:return self.color[ids]
        w=self.alpha[ids]/np.maximum(dist,1e-6)**3
        w/=np.maximum(w.sum(1,keepdims=True),1e-20)
        return np.sum(self.color[ids]*w[:,:,None],axis=1)

def bake_texture(xyz,tri,uv,size,field,log):
    from PIL import Image
    # UVAtlas v points upwards; GLB texture v points downwards. Exporter
    # receives (u,1-v), and the raster below uses the same top-down layout.
    pixels=uv*np.array([size,size]);pixels[:,1]=size-pixels[:,1]
    tex=np.zeros((size,size,3),dtype=np.uint8);covered=np.zeros((size,size),bool)
    pending_points=[];pending_pixels=[];pending=0
    def flush():
        nonlocal pending
        if not pending:return
        pts=np.concatenate(pending_points);loc=np.concatenate(pending_pixels)
        colors=np.rint(np.clip(field.sample(pts),0,1)*255).astype(np.uint8)
        tex[loc[:,1],loc[:,0]]=colors;covered[loc[:,1],loc[:,0]]=True
        pending_points.clear();pending_pixels.clear();pending=0
    # Vectorized scan conversion in bounded batches. Long or degenerate
    # triangles are handled without allocating an entire giant bounding box.
    for face in tri:
        t=pixels[face];v=xyz[face]
        lo=np.maximum(np.ceil(t.min(0)-.5).astype(int),0);hi=np.minimum(np.floor(t.max(0)-.5).astype(int),size-1)
        if np.any(hi<lo):continue
        a,b,c=t
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-12:continue
        for yy in range(lo[1],hi[1]+1,64):
            xx,ys=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(yy,min(yy+64,hi[1]+1)))
            px=xx.ravel()+.5;py=ys.ravel()+.5
            wa=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/den
            wb=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/den
            wc=1-wa-wb;inside=(wa>=-1e-5)&(wb>=-1e-5)&(wc>=-1e-5)
            if not np.any(inside):continue
            pts=wa[inside,None]*v[0]+wb[inside,None]*v[1]+wc[inside,None]*v[2]
            loc=np.column_stack([xx.ravel()[inside],ys.ravel()[inside]])
            pending_points.append(pts);pending_pixels.append(loc);pending+=len(pts)
            if pending>=100_000:flush()
    flush()
    if not np.any(covered):raise ValueError('Empty UV bake.')
    log(f'UV pixels covered: {covered.mean():.1%}. Padding chart borders.')
    # Only grow a narrow gutter; never fill the whole atlas with distant data.
    distances,indices=distance_transform_edt(~covered,return_indices=True)
    gutter=(~covered)&(distances<=5)
    tex[gutter]=tex[indices[0][gutter],indices[1][gutter]]
    return Image.fromarray(tex)

def export_region(mesh,data,args,output_path,log,field=None):
    xyz=np.asarray(mesh.vertices,dtype='f4');tri=np.asarray(mesh.triangles,dtype='u4');normals=np.asarray(mesh.vertex_normals,dtype='f4')
    if field is None:field=ColorField(data)
    glb=GLB();prims=[]
    if args.geometry_only:
        colors=field.sample(xyz)
        colors=np.where(colors<=.04045,colors/12.92,((colors+.055)/1.055)**2.4)
        prims.append(glb.primitive(xyz,tri,normals,colors=colors))
    else:
        for i,g in enumerate(partition_faces(xyz,tri,args.parts)):
            faces=tri[g];used,inverse=np.unique(faces,return_inverse=True);vertices=xyz[used];faces=inverse.reshape(-1,3).astype('u4')
            log(f'UV atlas {i+1}/{args.parts}: {len(faces):,} triangles.')
            atlas=xatlas.Atlas();atlas.add_mesh(vertices,faces,normals[used])
            chart=xatlas.ChartOptions();chart.max_iterations=2
            pack=xatlas.PackOptions();pack.resolution=args.texture;pack.padding=5;pack.bilinear=True
            atlas.generate(chart_options=chart,pack_options=pack)
            remap,indices,uv=atlas[0]
            # xatlas resolution is a target, not a strict promise. Baking uses
            # normalized UVs and the requested exact output resolution.
            v=vertices[remap];n=normals[used][remap]
            log(f'Baking {args.texture} x {args.texture} texture from original splats.')
            image=bake_texture(v,indices,uv,args.texture,field,log)
            glbuv=uv.copy();glbuv[:,1]=1-glbuv[:,1]
            prims.append(glb.primitive(v,indices,n,glbuv,image))
    glb.node(output_path.stem,prims);glb.save(output_path)
    log(f'Saved {output_path.name}: {output_path.stat().st_size/2**20:.1f} MiB.')

def combine_glbs(paths,output):
    """Stream-merge GLBs written by GLB above, without recompressing textures."""
    result={'asset':{'version':'2.0','generator':'Experimental Gaussian Surface Converter'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'buffers':[],'materials':[],'textures':[],'images':[],'samplers':[],'extensionsUsed':['KHR_materials_unlit']}
    chunks=[];total_binary=0
    for path in paths:
        with open(path,'rb') as f:
            magic,version,total=struct.unpack('<III',f.read(12))
            if magic!=0x46546c67 or version!=2:raise ValueError('Invalid GLB')
            jl,jtype=struct.unpack('<II',f.read(8));d=json.loads(f.read(jl));bl,btype=struct.unpack('<II',f.read(8));offset=f.tell()
        offsets={k:len(result[k]) for k in ['nodes','meshes','accessors','bufferViews','materials','textures','images','samplers']}
        for v in d['bufferViews']:v['buffer']=0;v['byteOffset']=v.get('byteOffset',0)+total_binary
        for a in d['accessors']:a['bufferView']+=offsets['bufferViews']
        for im in d['images']:im['bufferView']+=offsets['bufferViews']
        for tex in d['textures']:tex['source']+=offsets['images'];tex['sampler']+=offsets['samplers']
        for mat in d['materials']:
            p=mat['pbrMetallicRoughness']
            if 'baseColorTexture' in p:p['baseColorTexture']['index']+=offsets['textures']
        for mesh in d['meshes']:
            for prim in mesh['primitives']:
                prim['indices']+=offsets['accessors'];prim['material']+=offsets['materials']
                prim['attributes']={k:v+offsets['accessors'] for k,v in prim['attributes'].items()}
        for node in d['nodes']:node['mesh']+=offsets['meshes']
        result['scenes'][0]['nodes'].extend(n+offsets['nodes'] for n in d['scenes'][0]['nodes'])
        for k in offsets:result[k].extend(d[k])
        chunks.append((path,offset,bl));total_binary+=bl
    result['buffers']=[{'byteLength':total_binary}]
    j=json.dumps(result,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    total=12+8+len(j)+8+total_binary
    if total>=2**32:raise ValueError('Combined GLB exceeds 4 GiB. Use the individual region GLBs.')
    with open(output,'wb') as dest:
        dest.write(struct.pack('<III',0x46546c67,2,total));dest.write(struct.pack('<II',len(j),0x4e4f534a));dest.write(j);dest.write(struct.pack('<II',total_binary,0x004e4942))
        for path,offset,length in chunks:
            with open(path,'rb') as src:
                src.seek(offset);left=length
                while left:
                    b=src.read(min(left,2**20))
                    if not b:raise ValueError('Truncated source GLB')
                    dest.write(b);left-=len(b)
