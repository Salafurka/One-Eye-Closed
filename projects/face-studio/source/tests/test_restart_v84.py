"""Regression tests for persistent RTSP sessions across camera STOP / START."""
import sys
from pathlib import Path
import tempfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from video_rtsp import VideoRTSPPublisher

class DummyProc:
    def __init__(self):self.terminated=False
    def poll(self):return None if not self.terminated else 0

class DummyFeed:
    def __init__(self):
        self.proc=DummyProc();self.error='';self.frames=[];self.name='facetrack';self.sent=0
    def submit(self,frame):self.frames.append(frame.copy())

def test_start_reuses_existing_healthy_rtsp_server_and_resumes():
    with tempfile.TemporaryDirectory() as d:
        v=VideoRTSPPublisher(d)
        v.active=True;v.paused=True
        v.server=DummyProc();v.main_feed=DummyFeed()
        v._started_config=(8555,960,15,False,50,256,10,'head',5)
        v.stop=lambda: (_ for _ in ()).throw(AssertionError('Server restarted unexpectedly'))
        assert v.start(port=8555,width=960,fps=15,portraits_enabled=False,
                       max_portraits=50,portrait_size=256,portrait_fps=10,
                       portrait_mode='head',prewarm=5) is True
        assert v.active and not v.paused
        assert not v.server.terminated

def test_pausing_keeps_process_alive_and_outputs_black():
    with tempfile.TemporaryDirectory() as d:
        v=VideoRTSPPublisher(d)
        v.active=True;v.server=DummyProc();v.main_feed=DummyFeed()
        v.width,v.height=640,360
        v.portrait_enabled=True;v.atlas_feed=DummyFeed()
        v.feeds={1:DummyFeed(),2:DummyFeed()}
        v.pause()
        assert v.paused and v.active and not v.server.terminated
        assert v.main_feed.frames[-1].shape==(360,640,3)
        assert v.main_feed.frames[-1].max()==0
        assert v.atlas_feed.frames[-1].max()==0
        for feed in v.feeds.values():assert feed.frames[-1].max()==0
        v.submit(np.ones((360,640,3),np.uint8)*255)
        assert v.main_feed.frames[-1].max()==0  # paused frames are not published
        v.resume()
        v.submit(np.ones((360,640,3),np.uint8)*255)
        assert v.main_feed.frames[-1].max()==255

def test_ui_stop_keeps_video_service_but_close_shuts_down():
    from pathlib import Path
    text=(Path(__file__).resolve().parents[1]/'main.py').read_text(encoding='utf-8')
    stop=text.split('    def stop(self):\n        if self.worker:',1)[1].split('    def send_values(',1)[0]
    assert 'self.video_stream.pause()' in stop
    assert 'self.video_stream.stop()' not in stop
    assert 'self.stop();self.video_stream.stop()' in text
