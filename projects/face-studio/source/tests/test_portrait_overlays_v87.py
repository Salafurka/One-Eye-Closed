"""New independent portrait dimensions / overlay routing regression tests."""
from pathlib import Path
import ast
import numpy as np
import cv2
from video_rtsp import crop_portrait,portrait_with_annotations,VideoRTSPPublisher,make_atlas

MAIN=Path(__file__).resolve().parents[1]/'main.py'
SOURCE=MAIN.read_text(encoding='utf-8')

def sample():
    image=np.full((480,640,3),25,np.uint8)
    person={'id':17,'box':(.28,.12,.4,.8)}
    face={'id':41,'box':(.4,.18,.16,.18),'expression':'kiss_like','landmarks':[]}
    return image,person,face

def test_portrait_vertical_dimensions_and_no_stretch():
    image,person,face=sample()
    vertical=crop_portrait(image,person['box'],face['box'],256,'head',360,640)
    horizontal=crop_portrait(image,person['box'],face['box'],256,'head',640,360)
    assert vertical.shape==(640,360,3)
    assert horizontal.shape==(360,640,3)
    # Uniform image should remain uniform; crop is padded, never stretched.
    assert np.all(vertical[320,180]==25)
    assert np.all(horizontal[180,320]==25)

def test_independent_yolo_media_pipe_and_caption():
    image,person,face=sample()
    plain=portrait_with_annotations(image,person,face,[],256,'head',360,640,{})
    yolo=portrait_with_annotations(image,person,face,[],256,'head',360,640,{'yolo':True})
    mp=portrait_with_annotations(image,person,face,[],256,'head',360,640,{'mediapipe':True})
    cap=portrait_with_annotations(image,person,face,[],256,'head',360,640,{'expressions':True})
    assert plain.shape==yolo.shape==mp.shape==cap.shape==(640,360,3)
    assert np.any(yolo!=plain)
    assert np.any(mp!=plain)
    assert np.any(cap!=plain)
    assert np.all(plain[320,180]==25)

def test_custom_border_color_and_thickness():
    image,person,face=sample()
    green=portrait_with_annotations(image,person,face,[],256,'body',360,640,
                                    {'yolo':True},{'person_color':'#00ff00','thickness':5})
    red=portrait_with_annotations(image,person,face,[],256,'body',360,640,
                                  {'yolo':True},{'person_color':'#ff0000','thickness':1})
    assert not np.array_equal(green,red)
    assert np.any((green[:,:,1]>180)&(green[:,:,0]<80))
    assert np.any((red[:,:,2]>180)&(red[:,:,0]<80))

def test_dynamic_configuration_keys_present():
    tree=ast.parse(SOURCE)
    for entry in ('portrait_width','portrait_height','portrait_overlay_slots','overlay_style',
                  'face_labels','person_labels','object_labels','face_thickness','person_thickness','object_thickness'):
        assert entry in SOURCE
    assert "page('CAMERA')" in SOURCE
    assert "page('VIDEO')" in SOURCE
    assert 'Configure overlays for /person1–/person50' in SOURCE

def test_atlas_letterboxes_tall_portraits():
    tall=np.full((640,360,3),255,np.uint8)
    atlas=make_atlas({1:tall},128)
    assert atlas.shape==(640,1280,3)
    assert np.max(atlas[50:80,30:95])==255
    assert np.sum(atlas[:,128:])==0
