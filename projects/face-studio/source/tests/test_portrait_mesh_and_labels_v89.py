"""v8.9 regression: independent mesh dots and expression captions in person RTSP frames."""
import numpy as np
from types import SimpleNamespace
from video_rtsp import crop_portrait, portrait_with_annotations, VideoRTSPPublisher, matching_face
from vision_utils import FACE_OVAL


def _scene():
    image=np.full((480,640,3),(25,35,45),np.uint8)
    person={'id':1,'box':(.2,.12,.60,.76)}
    face={'id':42,'box':(.4,.24,.20,.28),
          'expression':'kiss_like','features':{'kiss_like':.67,'pout_like':.63}}
    points=[SimpleNamespace(x=.50,y=.38) for _ in range(478)]
    theta=np.linspace(0,2*np.pi,len(FACE_OVAL),endpoint=False)
    for i,a in zip(FACE_OVAL,theta):
        points[i]=SimpleNamespace(x=.50+.08*np.sin(a),y=.38+.11*np.cos(a))
    face['landmarks']=points
    return image,person,face


def test_portrait_mesh_independent_and_caption_readable():
    frame,person,face=_scene()
    for size in [(128,256),(256,448),(360,640),(640,360)]:
        w,h=size
        clean=crop_portrait(frame,person['box'],face['box'],256,'head',w,h)
        dots=portrait_with_annotations(frame,person,face,[],256,'head',w,h,{'mesh_dots':True})
        caption=portrait_with_annotations(frame,person,face,[],256,'head',w,h,{'expressions':True})
        both=portrait_with_annotations(frame,person,face,[],256,'head',w,h,{'mesh_dots':True,'expressions':True})
        assert clean.shape==dots.shape==caption.shape==both.shape==(h,w,3)
        assert np.any(dots!=clean), f'mesh dots missing for {size}'
        assert np.any(caption!=clean), f'caption missing for {size}'
        assert np.any(both!=dots) and np.any(both!=caption)
        # v9.0: no fixed banner at (4,4); text is attached to face box.
        assert tuple(caption[4,4])!=(28,34,39)


def test_portrait_metadata_includes_features_for_original_expression_text(tmp_path):
    frame,person,face=_scene()
    publisher=VideoRTSPPublisher(tmp_path)
    publisher.active=True
    publisher.portrait_enabled=True
    publisher.submit_people(frame,[person],[face],[])
    with publisher.scene_lock:
        raw,persons,faces,objects=publisher.scene
    assert faces[0]['features']=={'kiss_like':.67,'pout_like':.63}
    assert len(faces[0]['landmarks'])==478
    assert matching_face(person['box'],faces)['id']==42
    result=portrait_with_annotations(raw,persons[0],faces[0],objects,256,'head',360,640,
                                     {'expressions':True,'mesh_dots':True})
    assert result.shape==(640,360,3)
    assert np.any(result!=crop_portrait(raw,person['box'],face['box'],256,'head',360,640))


def test_old_portrait_config_defaults_while_allowing_independent_overrides():
    from pathlib import Path
    source=(Path(__file__).resolve().parents[1]/'main.py').read_text(encoding='utf-8')
    assert "key in ('expressions','mesh_dots')" in source
    assert "('mesh_dots','Mesh dots')" in source
    assert "('expressions','Expression text')" in source
    assert 'self.portrait_overlay_slots[str(slot)][k]=var.get()' in source
