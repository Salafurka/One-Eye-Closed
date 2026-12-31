from pathlib import Path
import ast,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from vision_utils import (
    BLENDSHAPES,EXPRESSIONS,GLOBAL_KEYS,FACE_KEYS,PERSON_KEYS,OBJECT_KEYS,
    MAX_FACES,MAX_PERSONS,MAX_OBJECTS,COCO_CLASSES,COCO_LABEL_PL,object_class_channels,
    class_filter_ids,features,expression_label,StableTracking,close_pairs,
    possible_contact_pairs,Hysteresis,
)

def test_all_media_pipe_blendshapes_and_features():
    assert len(BLENDSHAPES)==52
    assert len(BLENDSHAPES)==len(set(BLENDSHAPES))
    f=features({'mouthSmileLeft':1,'mouthSmileRight':1})
    assert abs(f['smile']-1)<1e-8
    assert set(f)==set(EXPRESSIONS)
    assert all(0<=v<=1 for v in f.values())
    assert expression_label(f)[0]=='smile'

def test_tracker_retains_id_and_renews_far_target():
    t=StableTracking()
    a=t.assign([{'box':(.1,.1,.1,.2)}],0)[0]
    b=t.assign([{'box':(.12,.11,.1,.2)}],.1)[0]
    assert a['id']==b['id']==1
    c=t.assign([{'box':(.8,.8,.1,.1)}],.2)[0]
    assert c['id']==2

def test_geometric_closeness_and_contact():
    close=close_pairs([{'id':1,'box':(.1,.2,.2,.4)},
                       {'id':2,'box':(.29,.2,.2,.4)}])
    assert len(close)==1
    pts_a=[(.1,.1,.9)]*17;pts_b=[(.9,.9,.9)]*17
    pts_a[9]=(.50,.50,.95);pts_b[10]=(.515,.51,.95)
    pairs=possible_contact_pairs([
        {'id':1,'box':(.1,.2,.2,.4),'keypoints':pts_a},
        {'id':2,'box':(.4,.2,.2,.4),'keypoints':pts_b},
    ])
    assert len(pairs)==1 and pairs[0][2]>.6
    pts_b[10]=(.8,.9,.9)
    assert not possible_contact_pairs([{'id':1,'keypoints':pts_a}, {'id':2,'keypoints':pts_b}])

def test_contact_hysteresis_edges():
    h=Hysteresis(on_frames=2,off_frames=3)
    assert h.update(True)==(False,0,0)
    assert h.update(True)==(True,1,0)
    assert h.update(True)==(True,0,0)
    assert h.update(False)==(True,0,0)
    assert h.update(False)==(True,0,0)
    assert h.update(False)==(False,0,1)

def test_coco_80_and_class_filters():
    assert len(COCO_CLASSES)==80 and len(set(COCO_CLASSES))==80
    assert (COCO_CLASSES[41],COCO_CLASSES[56],COCO_CLASSES[57],COCO_CLASSES[67]) == (
        'cup','chair','couch','cell phone')
    assert len(object_class_channels())==79
    assert class_filter_ids(True,False,[])==[0]
    assert class_filter_ids(False,True,[41,56,57,67])==[41,56,57,67]
    assert class_filter_ids(True,True,[41,56,57,67])==[0,41,56,57,67]
    assert MAX_FACES==50 and MAX_PERSONS>=50 and MAX_OBJECTS>=50
    assert not any('gender' in key for key in FACE_KEYS)

def test_output_catalog_has_checkbox_for_every_channel():
    # Isolate pure UI catalogue function without importing webcam/MediaPipe UI.
    source=Path(__file__).resolve().parents[1].joinpath('main.py').read_text()
    tree=ast.parse(source)
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='output_catalog')
    ns={k:v for k,v in globals().items() if k in (
        'BLENDSHAPES','EXPRESSIONS','GLOBAL_KEYS','FACE_KEYS','PERSON_KEYS',
        'OBJECT_KEYS','MAX_FACES','MAX_PERSONS','MAX_OBJECTS','COCO_CLASSES','object_class_channels')}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<catalog>','exec'),ns)
    catalog=ns['output_catalog']()
    keys=[x[1] for x in catalog]
    assert len(keys)==len(set(keys))
    assert len(keys)>5000
    for x in ('people_count','contact_start','close_start','object1_class_id','person50_x',
              'face1_bs_mouthSmileLeft','face50_smile','cell_phone_count','cup_count',
              'chair_enter','couch_detected'):
        assert x in keys
    assert not any('gender' in key for key in keys)
