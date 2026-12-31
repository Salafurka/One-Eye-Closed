"""Version 9.1 functional tests not tied to the old 5-voice limit."""
import sys
import queue
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from speech_engine import VOICE_COUNT, SpeechService, default_voice
from voice_assignment import VoiceAssigner
from audio_rtsp import RTSPAudioServer

class MockOSC:
    def __init__(self):
        self.port = 9000
        self.text = []
        self.values = []
    def send_text(self, key, value, port=None):
        self.text.append((key, value, port))

class MockApp:
    def __init__(self):
        self.osc=MockOSC()
        self.events=queue.Queue()
        self.values=[]
    def send_speech_value(self, key, value):
        self.values.append((key, value))


def test_fifteen_defaults_and_legacy_five_voice_settings(tmp_path):
    assert VOICE_COUNT == 15
    service = SpeechService(MockApp(), tmp_path)
    try:
        assert len(service.voices) == 15
        old = [default_voice(i) for i in range(1,6)]
        old[1]['rate'] = 4
        service.configure({'voices':old,'http_port':8765,'text_port':9001,'rtsp_streams':5})
        assert len(service.options['voices']) == 15
        assert service.options['voices'][1]['rate']==4
        assert service.options['voices'][14]['enabled'] is False
    finally:
        service.shutdown()


def test_auto_assign_fifteen_people():
    a=VoiceAssigner(slots=15)
    persons=[{'id':i,'box':(i/18.0,.1,.04,.6)} for i in range(1,16)]
    mapping=a.update([],persons,now=1.0,enabled=[True]*15)
    assert len(mapping) == 15
    assert mapping[15]['person_id'] == 15


def test_short_event_reaction_bypasses_period_and_drops_stale_queue(tmp_path):
    app=MockApp()
    service=SpeechService(app,tmp_path)
    try:
        settings=[default_voice(i) for i in range(1,16)]
        settings[0]['enabled']=True
        settings[0]['interval']=100
        service.configure({'voices':settings,'http_port':8765,'text_port':9001,
                           'fast_reactions':True,'reaction_cooldown':.3})
        service.enabled=True
        state=service.voices[0]
        service.observe({'people_count':0,'face_count':0}, [], {})
        first=state.jobs.get_nowait()
        assert '0 osób' in first[0]
        service.observe({'people_count':1,'face_count':0}, [], {})
        second=state.jobs.get_nowait()
        assert '1 osoba' in second[0]
        assert second[1] > first[1]
    finally:
        service.shutdown()


def test_live_text_caption_events_and_clearing(tmp_path):
    app=MockApp()
    service=SpeechService(app,tmp_path)
    try:
        conf=default_voice(15)
        service._emit_caption(15,'Osoba weszła',conf,status='speaking')
        service._emit_caption(15,'',conf,status='idle')
        service._emit_caption(15,'  ',conf,status='idle')
        assert app.osc.text == [('voice15_speech_text','Osoba weszła',9001)]
        # A legacy voice 1 duplicate would create two rows for the same utterance.
        service._emit_caption(1,'Nowa wypowiedz',default_voice(1),status='speaking')
        assert app.osc.text[-1] == ('voice1_speech_text','Nowa wypowiedz',9001)
        assert len(app.osc.text)==2
    finally:
        service.shutdown()


def test_rtsp_config_has_fifteen_paths(tmp_path):
    server=RTSPAudioServer(tmp_path)
    config=server._config(8554)
    text=config.read_text('utf-8')
    assert 'voice15:' in text
    assert text.count('source: publisher')==15
    assert 'moq: false' in text
