"""v9.0: per-person RTSP overlays must match labels of the main preview."""
from types import SimpleNamespace
import cv2
import numpy as np
from video_rtsp import VideoRTSPPublisher, portrait_with_annotations, crop_portrait


def _fixture():
    frame=np.full((720,1280,3),(45,55,60),np.uint8)
    person={'id':9,'box':(.26,.14,.42,.78)}
    face={'id':24,'box':(.40,.28,.16,.25),
          'features':{'kiss_like':.67,'pout_like':.63},'expression':'kiss_like',
          'landmarks':[SimpleNamespace(x=.48,y=.395) for _ in range(478)]}
    objects=[{'box':(.10,.35,.31,.39),'class_id':62,'confidence':.38},
             {'box':(.57,.38,.30,.45),'class_id':56,'confidence':.39}]
    return frame,person,face,objects


def _rect(frame, box, person, face, width, height):
    _,(x0,y0,x1,y1)=crop_portrait(frame,person['box'],face['box'],256,'head',width,height,True)
    sx,sy=frame.shape[1],frame.shape[0]
    x,y,w,h=box
    return (round((x*sx-x0)*width/(x1-x0)),
            round((y*sy-y0)*height/(y1-y0)))


def test_main_style_labels_follow_their_boxes_not_portrait_top():
    frame,person,face,objects=_fixture()
    for width,height in [(360,640),(256,448),(640,360)]:
        clean=crop_portrait(frame,person['box'],face['box'],256,'head',width,height)
        yolo=portrait_with_annotations(frame,person,face,objects,256,'head',width,height,
                                       {'yolo':True})
        all_overlay=portrait_with_annotations(frame,person,face,objects,256,'head',width,height,
                                              {'yolo':True,'mediapipe':True,'expressions':True})
        only_face=portrait_with_annotations(frame,person,face,objects,256,'head',width,height,
                                            {'expressions':True})
        assert all_overlay.shape == yolo.shape == clean.shape
        # The bright green PERSON label and orange object labels were absent in v8.9.
        yolo_vs_clean=cv2.absdiff(yolo,clean)
        assert np.count_nonzero(yolo_vs_clean)>120
        # Face-label glyphs are placed near face bounding box, NOT on a top banner.
        assert not np.array_equal(all_overlay, yolo)
        assert tuple(only_face[4,4]) == tuple(clean[4,4])
        fx,fy=_rect(frame,face['box'],person,face,width,height)
        left=max(0,fx-10);right=min(width,fx+170)
        top=max(0,fy-55);bottom=min(height,fy+30)
        assert np.count_nonzero(cv2.absdiff(only_face[top:bottom,left:right],
                                              clean[top:bottom,left:right])) > 20


def test_object_confidence_is_kept_on_portrait_compositor_boundary(tmp_path):
    frame,person,face,objects=_fixture()
    publisher=VideoRTSPPublisher(tmp_path)
    publisher.active=True
    publisher.portrait_enabled=True
    publisher.submit_people(frame,[person],[face],objects)
    with publisher.scene_lock:
        raw,persons,faces,received=publisher.scene
    assert received[0]['class_id']==62
    assert received[0]['confidence']==.38
    assert received[1]['class_id']==56
    assert received[1]['confidence']==.39
    result=portrait_with_annotations(raw,persons[0],faces[0],received,256,'head',360,640,
                                     {'yolo':True,'expressions':True})
    assert result.shape==(640,360,3)
    assert np.count_nonzero(result)>100


def test_yolo_and_face_labels_switch_off_independently():
    frame,person,face,objects=_fixture()
    clean=crop_portrait(frame,person['box'],face['box'],256,'head',360,640)
    none=portrait_with_annotations(frame,person,face,objects,256,'head',360,640,{})
    face_only=portrait_with_annotations(frame,person,face,objects,256,'head',360,640,
                                       {'expressions':True})
    yolo_only=portrait_with_annotations(frame,person,face,objects,256,'head',360,640,
                                       {'yolo':True})
    assert np.array_equal(none,clean)
    assert not np.array_equal(face_only,clean)
    assert not np.array_equal(yolo_only,clean)
