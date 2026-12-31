"""Regression checks for master opacity and independent portrait privacy masks."""
import numpy as np
import cv2
from types import SimpleNamespace
from pathlib import Path
from blob_overlay import paint_blob,clamp_opacity
from video_rtsp import portrait_with_annotations,crop_portrait
from vision_utils import FACE_OVAL


def _scene():
    img=np.full((480,640,3),(14,28,42),dtype=np.uint8)
    person={'id':12,'box':(.25,.10,.50,.80)}
    face={'id':8,'box':(.37,.19,.22,.29),'expression':'kiss_like','landmarks':[]}
    return img,person,face


def test_opaque_blob_replaces_face_pixels_not_background():
    img=np.full((240,320,3),(15,35,65),np.uint8)
    pts=[(130,60),(170,80),(160,150),(115,120)]
    paint_blob(img,pts,(0,255,0),100,(110,50,190,170))
    assert tuple(img[100,140])==(0,255,0)
    assert tuple(img[10,10])==(15,35,65)


def test_opacity_zero_half_and_full():
    blank=np.zeros((200,200,3),np.uint8)
    pts=[(70,70),(130,70),(130,130),(70,130)]
    paint_blob(blank,pts,(100,150,200),0,(70,70,130,130))
    assert np.count_nonzero(blank)==0
    paint_blob(blank,pts,(100,150,200),50,(70,70,130,130))
    assert tuple(blank[100,100])==(50,75,100)
    assert clamp_opacity('150')==1 and clamp_opacity('-50')==0


def test_portrait_blob_is_independent_of_main_overlays():
    image,person,face=_scene()
    pts=[SimpleNamespace(x=.48,y=.32) for _ in range(max(FACE_OVAL)+1)]
    theta=np.linspace(0,2*np.pi,len(FACE_OVAL),endpoint=False)
    for i,angle in zip(FACE_OVAL,theta):
        pts[i]=SimpleNamespace(x=.48+.10*np.cos(angle),y=.32+.12*np.sin(angle))
    face['landmarks']=pts
    original=crop_portrait(image,person['box'],face['box'],256,'head',360,640)
    blocked=portrait_with_annotations(image,person,face,[],256,'head',360,640,
                {'blob_fill':True,'blob_opacity':'100'}, {'blob_color':'#ff0000','blob_opacity':27})
    off=portrait_with_annotations(image,person,face,[],256,'head',360,640,
                {'blob_fill':False,'blob_opacity':'100'}, {'blob_color':'#ff0000','blob_opacity':27})
    assert blocked.shape==(640,360,3)
    assert not np.array_equal(blocked,original)
    assert np.array_equal(off,original)
    assert np.any((blocked[:,:,2]==255)&(blocked[:,:,0]==0))
    # A slot set to Global inherits the configured 0% (no fill).
    transparent=portrait_with_annotations(image,person,face,[],256,'head',360,640,
                {'blob_fill':True,'blob_opacity':'Global'}, {'blob_color':'#ff0000','blob_opacity':0})
    assert np.array_equal(transparent,original)


def test_padded_oval_and_caption_fit_in_narrow_portrait():
    image,person,face=_scene()
    # Use actual MediaPipe-style landmark objects; previous version indexed
    # landmarks as tuples and failed to draw the face contour.
    pts=[SimpleNamespace(x=.48,y=.32) for _ in range(max(FACE_OVAL)+1)]
    theta=np.linspace(0,2*np.pi,len(FACE_OVAL),endpoint=False)
    for i,angle in zip(FACE_OVAL,theta):
        pts[i]=SimpleNamespace(x=.48+.10*np.cos(angle),y=.32+.12*np.sin(angle))
    face['landmarks']=pts
    for width,height in [(128,256),(256,448),(360,640),(640,360)]:
        out=portrait_with_annotations(image,person,face,[],256,'head',width,height,
                      {'blob_fill':True,'mediapipe':True,'expressions':True,'blob_opacity':'100'},
                      {'blob_color':'#ff0000','blob_opacity':27})
        assert out.shape==(height,width,3)
        assert np.any(out[:,:,2]==255)
        # v9.0: caption follows the local face box, not the top-left corner.
        assert tuple(out[4,4])!=(28,34,39)


def test_source_has_persistent_per_person_controls():
    source=(Path(__file__).resolve().parents[1]/'main.py').read_text(encoding='utf-8')
    assert "'blob_fill'" in source
    assert "'portrait_blob_opacity'" in source
    assert 'Blob fill opacity' in source
    assert 'video_stream.blob_opacity_slots' in source
