import sys
from pathlib import Path
import tempfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from video_rtsp import VideoRTSPPublisher,fit_letterbox

def test_letterbox_keeps_dimensions_and_color():
    f=np.full((300,300,3),[5,90,230],dtype=np.uint8)
    o=fit_letterbox(f,960,540)
    assert o.shape==(540,960,3)
    assert np.all(o[:,0,:]==0)
    assert np.all(o[270,480]==[5,90,230])

def test_config_and_ffmpeg_publish_annotated_path():
    with tempfile.TemporaryDirectory() as d:
        v=VideoRTSPPublisher(d)
        txt=v._config(8555).read_text()
        assert 'rtspAddress: :8555' in txt
        assert '  facetrack:' in txt
        assert 'rtspTransports: [tcp]' in txt
        assert 'moq: false' in txt
        assert v.url('192.168.137.1')=='rtsp://192.168.137.1:8555/facetrack'
        args=v._command('ffmpeg')
        assert '-c:v' in args and 'libx264' in args
        assert args[-1]=='rtsp://127.0.0.1:8555/facetrack'
        assert '-an' in args

def test_latest_frame_doesnt_block_inference():
    with tempfile.TemporaryDirectory() as d:
        v=VideoRTSPPublisher(d)
        v.active=True
        frame=np.zeros((60,80,3),dtype=np.uint8)
        v.submit(frame)
        frame[:]=255
        assert np.all(v.latest==0)
        v.stop()
