import ast
import json
import socket
import sys
import urllib.request
import wave
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from vision_utils import (EXPRESSIONS,BLENDSHAPES,FEATURES_PL,EXPRESSION_RANK,
                          EXPRESSION_TRIGGERS,features,expression_label)
from speech_engine import (narration, SpeechService, installed_voices, polish_count,
                           default_voice,validate_voice,sapi_markup, VOICE_COUNT,LocalMixer)


def test_derived_values_and_patterns():
    assert len(EXPRESSIONS)>=60
    assert len(BLENDSHAPES)==52
    assert set(EXPRESSION_RANK).issubset(set(EXPRESSIONS))
    assert len(FEATURES_PL)>=len(EXPRESSION_RANK)
    fs=features({'browDownLeft':1,'browDownRight':1,'mouthPressLeft':1,
                 'mouthPressRight':1,'noseSneerLeft':.5,'noseSneerRight':.5})
    assert set(fs)==set(EXPRESSIONS)
    assert fs['angry_like']>.65
    assert expression_label(fs)[0]=='angry_like'
    fs=features({'mouthFrownLeft':1,'mouthFrownRight':1,'browInnerUp':.9})
    assert fs['sad_like']>.85
    fs=features({'eyeWideLeft':1,'eyeWideRight':1,'jawOpen':1,'browInnerUp':1})
    assert fs['surprise']>.9
    assert all(0<=x<=1 for x in fs.values())
    assert len(EXPRESSION_TRIGGERS)>8


def test_polish_narration_and_selection():
    assert polish_count(1,'osoba','osoby','osób')=='1 osoba'
    assert polish_count(2,'osoba','osoby','osób')=='2 osoby'
    assert polish_count(5,'osoba','osoby','osób')=='5 osób'
    assert polish_count(12,'osoba','osoby','osób')=='12 osób'
    data={'people_count':2,'face_count':1,'possible_contact':1}
    ff=features({'mouthSmileLeft':.95,'mouthSmileRight':.9})
    speak=narration(data,[{'features':ff}],{67:1,41:2},{})
    assert '2 osoby' in speak and 'Wykryte twarze: 1' in speak
    assert 'uśmiechnięta' in speak and 'telefon: 1' in speak
    assert 'Możliwy kontakt' in speak
    assert 'Obiekty:' not in narration(data,[],{67:1},{'objects':False})
    assert installed_voices()==[] if sys.platform!='win32' else True


def test_catalog_exposes_every_expression_and_trigger():
    tree=ast.parse((BASE/'main.py').read_text(encoding='utf-8'))
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='output_catalog')
    from vision_utils import (GLOBAL_KEYS,FACE_KEYS,PERSON_KEYS,OBJECT_KEYS,
       MAX_FACES,MAX_PERSONS,MAX_OBJECTS,COCO_CLASSES,object_class_channels)
    ns=globals().copy();ns.update(locals())
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<catalog>','exec'),ns)
    catalog=ns['output_catalog']()
    keys={r[1] for r in catalog}
    assert all(k in keys for k in ('sad_like','angry_like','fear_like','confused_like',
                                    'face50_angry_like','face50_cry_face_like',
                                    'sad_like_trigger','angry_like_trigger',
                                    'speech_seq','speech_active','speech_playing','speech_duration',
                                    'voice1_speech_seq','voice5_speech_duration'))
    assert not any('gender' in k for k in keys)
    assert all(next(d for _,q,d in catalog if q==k) for k in ('speech_active','speech_seq'))


class _FakeOSC:
    def __init__(self):self.values=[]
    def send(self,*args):self.values.append(args)

class _FakeAPP:
    def __init__(self):
        import queue
        self.events=queue.Queue()
        self.osc=_FakeOSC()
        self.osc.port=9000
    def send_speech_value(self,key,value):self.osc.send(key,value)


def test_fifteen_voices_and_independent_validation():
    assert VOICE_COUNT == 15
    voices=[default_voice(i) for i in range(1,6)]
    assert [v['enabled'] for v in voices]==[True,False,False,False,False]
    assert len({(v['pitch'],v['rate']) for v in voices})==5
    v=validate_voice(voices[2]);assert v['pitch']==3 and v['rate']==2
    assert '&lt;' in sapi_markup('test <script>&',pitch=5)
    assert '<pitch absmiddle="5">' in sapi_markup('test',pitch=5)
    bad=dict(voices[0],rate=50)
    import pytest
    with pytest.raises(ValueError):validate_voice(bad)


def test_wav_http_server_serves_each_voice_and_blocks_disabled(tmp_path):
    import urllib.error
    import pytest
    app=_FakeAPP();svc=SpeechService(app,tmp_path)
    cfg={'http_port':8765,'text_port':9001,'voices':[default_voice(i) for i in range(1,6)]}
    cfg['voices'][1]['enabled']=True
    cfg['voices'][2]['enabled']=True
    cfg['voices'][2]['send_audio']=False
    svc.configure(cfg)
    with svc.lock:svc.enabled=True
    for idx in (1,2,3):
        target=tmp_path/f'voice{idx}'/'latest.wav'
        with wave.open(str(target),'wb') as wav:
            wav.setnchannels(1);wav.setsampwidth(2)
            wav.setframerate(16000);wav.writeframes(b'\0\0'*30)
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
    cfg['http_port']=port
    svc.configure(cfg)
    svc._start_http(port)
    try:
        assert urllib.request.urlopen(f'http://127.0.0.1:{port}/voice1/latest.wav').read()[:4]==b'RIFF'
        assert urllib.request.urlopen(f'http://127.0.0.1:{port}/voice2/latest.wav').read()[:4]==b'RIFF'
        assert json.loads(urllib.request.urlopen(f'http://127.0.0.1:{port}/voice2/status.json').read())['voice']==2
        for path in ('voice3/latest.wav','voice4/status.json','voice5/latest.wav'):
            with pytest.raises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(f'http://127.0.0.1:{port}/{path}')
            assert exc.value.code==403
        # A path cannot escape the per-voice output folder.
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(f'http://127.0.0.1:{port}/voice1/../settings.json')
        cfg['voices'][1]['send_to_td']=False
        svc.configure(cfg)
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(f'http://127.0.0.1:{port}/voice2/latest.wav')
        assert exc.value.code==403
    finally:svc.shutdown()


def test_mixer_can_mix_two_voices_without_audio_device():
    import numpy as np
    mixer=LocalMixer()
    samples=np.zeros((100,2),dtype='float32')
    mixer.tracks[1]=(samples+.2,0)
    mixer.tracks[2]=(samples+.3,0)
    output=np.zeros((100,2),dtype='float32')
    mixer._callback(output,100,None,None)
    assert np.allclose(output,.25)
    assert not mixer.tracks
    mixer.stop()


def test_each_voice_can_be_scheduled_and_muted_independently(tmp_path):
    app=_FakeAPP();svc=SpeechService(app,tmp_path)
    cfg={'http_port':8765,'text_port':9001,'voices':[default_voice(i) for i in range(1,6)]}
    cfg['voices'][1]['enabled']=True
    cfg['voices'][0]['count']=True
    cfg['voices'][1]['count']=False
    cfg['voices'][1]['objects']=True
    cfg['voices'][1]['expressions']=False
    cfg['voices'][1]['contact']=False
    svc.configure(cfg)
    with svc.lock:svc.enabled=True
    svc.observe({'people_count':3,'face_count':0},[],{67:1})
    one,_=svc.voices[0].jobs.get_nowait()
    two,_=svc.voices[1].jobs.get_nowait()
    assert '3 osoby' in one
    assert '3 osoby' not in two and 'telefon' in two
    assert all(q.jobs.empty() for q in svc.voices[2:])
    cfg['voices'][0]['enabled']=False
    svc.configure(cfg)
    assert not svc.voices[0].playing
    svc.shutdown()
