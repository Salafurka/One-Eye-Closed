"""Smoke test of GLB parsing, samples, image resizing and complete orchestration.

Uses a fake gltfpack executable that copies input -> output. This does NOT
validate real gltfpack simplification and is documented as such.
"""
from __future__ import annotations
import io, json, os, struct, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

APP=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(APP))
from glb_core import read_glb_index, tri_count, image_payloads
from surface_guard import draw_samples, compare_surface
from app import run_file


def make_glb(path, res=2300):
    xyz=np.asarray([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                    [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],dtype='<f4')
    ind=np.asarray([0,2,1,0,3,2,4,5,6,4,6,7,
                    0,1,5,0,5,4,1,2,6,1,6,5,
                    2,3,7,2,7,6,3,0,4,3,4,7],dtype='<u4')
    uv=np.asarray([[0,0],[1,0],[1,1],[0,1],[0,0],[1,0],[1,1],[0,1]],dtype='<f4')
    im=Image.new('RGBA',(res,res),(100,200,130,255))
    img=io.BytesIO(); im.save(img,format='PNG'); image=img.getvalue()
    binchunk=bytearray();views=[]
    for part in [xyz.tobytes(),uv.tobytes(),ind.tobytes(),image]:
        while len(binchunk)%4:binchunk.append(0)
        views.append({'buffer':0,'byteOffset':len(binchunk),'byteLength':len(part)})
        binchunk.extend(part)
    while len(binchunk)%4:binchunk.append(0)
    model={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(binchunk)}],
           'bufferViews':views,
           'accessors':[{'bufferView':0,'componentType':5126,'count':8,'type':'VEC3'},
                       {'bufferView':1,'componentType':5126,'count':8,'type':'VEC2'},
                       {'bufferView':2,'componentType':5125,'count':36,'type':'SCALAR'}],
           'images':[{'bufferView':3,'mimeType':'image/png','name':'color'}],
           'textures':[{'source':0}],
           'materials':[{'name':'color','pbrMetallicRoughness':{'baseColorTexture':{'index':0}}}],
           'meshes':[{'primitives':[{'indices':2,'attributes':{'POSITION':0,'TEXCOORD_0':1},'material':0}]}],
           'nodes':[{'mesh':0}], 'scenes':[{'nodes':[0]}], 'scene':0}
    txt=json.dumps(model).encode();txt+=b' '*((-len(txt))%4)
    with path.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,12+8+len(txt)+8+len(binchunk)))
        f.write(struct.pack('<I4s',len(txt),b'JSON'));f.write(txt)
        f.write(struct.pack('<I4s',len(binchunk),b'BIN\x00'));f.write(binchunk)


def test():
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        source=d/'cube.glb';make_glb(source)
        idx=read_glb_index(source)
        assert tri_count(idx['data'])==12
        a=draw_samples(idx,count=2500,seed=31)
        b=draw_samples(idx,count=3750,seed=46)
        _,ref,_=compare_surface(a,b)
        ok,_,_=compare_surface(a,b,base_reference=ref)
        assert ok
        fake=d/'gltfpack'
        fake.write_text('#!/usr/bin/env python3\nimport sys,shutil\na=sys.argv\nshutil.copyfile(a[a.index("-i")+1],a[a.index("-o")+1])\n')
        fake.chmod(0o755)
        success=run_file(source,fake,1024,'smart',2000)
        assert success,'Expected output smaller with resized image'
        outputs=list((d/'SMART_REAL_REDUCTION_V6').glob('*.glb'))
        assert len(outputs)==1,outputs
        output=read_glb_index(outputs[0])
        assert tri_count(output['data'])==12
        assert len(output['data']['materials'])==1
        meta=image_payloads(output)[0]
        with outputs[0].open('rb') as f:
            f.seek(meta['offset'])
            buf=f.read(meta['length'])
        with Image.open(io.BytesIO(buf)) as im:
            assert im.size==(1024,1024),im.size
        reports=list((d/'SMART_REAL_REDUCTION_V6').glob('*.report.json'))
        rpt=json.loads(reports[0].read_text())
        assert rpt['file_reduction_pct']>1
        assert rpt['triangle_reduction_pct']==0
        print('SMOKE TEST OK')

if __name__=='__main__':test()
