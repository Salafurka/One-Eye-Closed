import ast
import sys
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from voice_assignment import VoiceAssigner, build_candidates
from speech_engine import SpeechService, default_voice, personal_narration


def face(fid, box, smile=.8):
    return {'id':fid, 'box':box, 'features':{'smile':smile,'happy_like':smile}, 'expression_code':2}


def person(pid, box):
    return {'id':pid, 'box':box}


def test_each_person_gets_different_stable_voice_and_keeps_it_when_order_changes():
    a=VoiceAssigner(hold_seconds=2)
    p1=person(11,(.10,.10,.24,.80))
    p2=person(22,(.55,.10,.24,.80))
    f1=face(101,(.15,.15,.12,.22))
    f2=face(202,(.62,.15,.10,.22))
    one=a.update([f1],[p1],10.0,[True]*5)
    assert one[1]['person_id']==11 and one[1]['face_id']==101
    both=a.update([f2,f1],[p2,p1],10.2,[True]*5)
    assert both[1]['person_id']==11 and both[2]['person_id']==22
    assert both[2]['face_id']==202
    assert both[1]['session']!=both[2]['session']
    # Swapping array order must not swap assigned voices.
    both=a.update([f2,f1],[p2,p1],10.4,[True]*5)
    assert both[1]['face_id']==101 and both[2]['face_id']==202


def test_temporarily_occluded_person_does_not_steal_new_slot():
    a=VoiceAssigner(hold_seconds=2)
    old=a.update([face(7,(.12,.13,.08,.12))],[],1,[True]*5)
    sid=old[1]['session']
    occluded=a.update([],[],1.7,[True]*5)
    assert occluded[1]['assigned'] and not occluded[1]['present']
    returned=a.update([face(7,(.13,.13,.08,.12))],[],2.1,[True]*5)
    assert returned[1]['session']==sid and returned[1]['present']
    empty=a.update([],[],4.5,[True]*5)
    assert not empty
    fresh=a.update([face(8,(.75,.13,.08,.12))],[],4.6,[True]*5)
    assert fresh[1]['session']!=sid


def test_disabled_voice_slots_are_skipped_and_five_limit():
    a=VoiceAssigner()
    people=[person(i,(i*.14,.2,.1,.6)) for i in range(1,8)]
    mapped=a.update([],people,1.0,[True,False,True,True,True])
    assert sorted(mapped)==[1,3,4,5]
    assert len(mapped)==4
    enabled=a.update([],people,1.3,[True]*5)
    assert len(enabled)==5 and enabled[1]['person_id']==1


def test_face_is_attached_to_person_not_as_extra_ghost_voice():
    p=person(10,(.1,.1,.6,.8))
    f=face(20,(.2,.2,.1,.1))
    candidates=build_candidates([f],[p])
    assert len(candidates)==1 and candidates[0]['face_id']==20


def test_personal_narration_only_uses_assigned_face():
    lease={'slot':2,'person_id':22,'face':face(9,(.1,.1,.1,.1),.9)}
    config=default_voice(2)
    config.update({'count':True,'expressions':True,'objects':False,'contact':False})
    text=personal_narration(lease,{'people_count':3}, {}, config)
    assert 'Osoba numer 2' in text
    assert 'uśmiechnięta' in text
    assert '3 osoby' not in text


class FakeOSC:
    port=9000
    def send_text(self,*args,**kwargs):pass
class FakeApp:
    def __init__(self):
        import queue
        self.events=queue.Queue()
        self.osc=FakeOSC()
        self.messages=[]
    def send_speech_value(self,k,v):self.messages.append((k,v))


def test_service_individual_metadata_and_releasing_voice(tmp_path):
    app=FakeApp()
    svc=SpeechService(app,tmp_path)
    voices=[default_voice(i) for i in range(1,6)]
    for voice in voices:
        voice['enabled']=True
        voice['count']=True
        voice['expressions']=True
        voice['objects']=False
    svc.configure({'auto_assign':True,'voices':voices,'http_port':8765,'text_port':9001})
    with svc.lock:svc.enabled=True
    # The first person appears, then second.
    svc.observe({'people_count':1}, [face(21,(.1,.15,.1,.2))], {},
                [person(31,(.05,.05,.22,.85))])
    assert svc.voices[0].person_id==31 and svc.voices[0].face_id==21
    assert svc.voices[1].person_id==0
    first_msg, first_token=svc.voices[0].jobs.get_nowait()
    assert 'Osoba numer 1' in first_msg
    svc.observe({'people_count':2}, [face(21,(.1,.15,.1,.2)),face(22,(.6,.15,.1,.2))], {},
                [person(31,(.05,.05,.22,.85)),person(32,(.55,.05,.22,.85))])
    assert svc.voices[1].person_id==32
    assert any(k=='voice2_person_id' and v==32 for k,v in app.messages)
    assert any(k=='voice1_smile' and v==.8 for k,v in app.messages)
    svc.assigner.hold_seconds=0.0
    svc.observe({'people_count':0}, [], {}, [])
    assert svc.voices[0].person_id==0 and svc.voices[1].person_id==0
    assert any(k=='voice2_assigned' and v==0 for k,v in app.messages)
    svc.shutdown()


def test_output_catalog_exposes_voice_based_outputs():
    import vision_utils
    tree=ast.parse((BASE/'main.py').read_text(encoding='utf-8'))
    fn=next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name=='output_catalog')
    ns={name:getattr(vision_utils,name) for name in ('GLOBAL_KEYS','EXPRESSIONS','BLENDSHAPES',
        'FACE_KEYS','PERSON_KEYS','OBJECT_KEYS','MAX_FACES','MAX_PERSONS','MAX_OBJECTS',
        'object_class_channels','COCO_CLASSES')}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'catalog','exec'),ns)
    catalog={row[1] for row in ns['output_catalog']()}
    assert {'auto_voice_count','voice1_face_id','voice5_person_id',
            'voice3_sad_like','voice4_angry_like','voice5_assigned'}.issubset(catalog)
