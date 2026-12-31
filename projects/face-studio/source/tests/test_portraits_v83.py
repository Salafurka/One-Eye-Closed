import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from video_rtsp import (PortraitSlots,crop_portrait,matching_face,make_atlas,
                        VideoRTSPPublisher,fit_letterbox)

def person(i,x=0.1,y=0.15):
    return {'id':i,'box':(x,y,.24,.75)}

def face(i,x=.14,y=.19):
    return {'id':i,'box':(x,y,.14,.16)}

def test_distinct_slots_and_reordering():
    p=PortraitSlots(50)
    a=p.update([person(11),person(12,.6)],[face(8)],1)
    assert a[1]['person_id']==11 and a[2]['person_id']==12
    b=p.update([person(12,.57),person(11,.12)],[],1.4)
    assert b[1]['person_id']==11 and b[2]['person_id']==12

def test_grace_then_recycle():
    p=PortraitSlots(2,missing_ttl=2.)
    assert p.update([person(1)],[],1)[1]['visible']
    assert not p.update([],[],2)[1]['visible']
    assert p.update([person(1)],[],2.5)[1]['visible']
    assert p.update([],[],5)=={}
    assert p.update([person(2)],[],6)[1]['person_id']==2

def test_fallback_media_pipe_only():
    p=PortraitSlots()
    a=p.update([], [face(12)],1)
    assert a[1]['person_id']==0 and a[1]['face_id']==12

def test_50_slots():
    p=PortraitSlots(50)
    a=p.update([person(i,i/51) for i in range(1,51)],[],10)
    assert len(a)==50 and a[50]['person_id']==50
    assert len(p.update([person(i,i/51) for i in range(1,52)],[],10.1))==50

def test_crop_retains_dimensions_and_image():
    img=np.full((480,640,3),[11,22,33],np.uint8)
    crop=crop_portrait(img,(.25,.15,.5,.7),(.35,.2,.2,.2),256,'head')
    assert crop.shape==(256,256,3) and crop.max()>0
    assert tuple(crop[128,128])==(11,22,33)
    crop2=crop_portrait(img,(.25,.15,.5,.7),None,160,'body')
    assert crop2.shape==(160,160,3)

def test_atlas_tile_addresses():
    images={1:np.full((128,128,3),77,np.uint8), 11:np.full((128,128,3),199,np.uint8),
            50:np.full((128,128,3),42,np.uint8)}
    atlas=make_atlas(images,128)
    assert atlas.shape==(640,1280,3)
    assert np.all(atlas[64,64]==77)
    assert np.all(atlas[192,64]==199)
    assert np.all(atlas[576,1216]==42)
    assert np.all(atlas[64,192]==0)

def test_config_and_urls(tmp_path):
    r=VideoRTSPPublisher(tmp_path)
    cfg=r._config(8555).read_text()
    assert '  facetrack:' in cfg and '  portraits:' in cfg
    assert '  person50:' in cfg and cfg.count('    source: publisher')==52
    assert r.url()=='rtsp://127.0.0.1:8555/facetrack'
    assert r.atlas_url()=='rtsp://127.0.0.1:8555/portraits'
    assert r.portrait_url(50)=='rtsp://127.0.0.1:8555/person50'
