"""FaceTrack Studio v8.4: real RTSP STOP/START test without camera/YOLO.

Uses test port 8655, not normal 8555. Requires installed Windows
MediaMTX and imageio-ffmpeg. No Windows UI or camera required.
"""
from pathlib import Path
import subprocess
import sys
import time
import traceback
import numpy as np
import imageio_ffmpeg
from video_rtsp import VideoRTSPPublisher

APP=Path(__file__).resolve().parent
PORT=8655
pub=VideoRTSPPublisher(APP)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
args=dict(port=PORT,width=640,fps=10,portraits_enabled=False,
          max_portraits=50,portrait_size=256,portrait_fps=10,
          portrait_mode='head',prewarm=5)

def feed_frame(brightness):
    image=np.zeros((360,640,3),np.uint8)
    image[:]=brightness
    for _ in range(10):
        pub.submit(image)
        time.sleep(.09)

def probe(label):
    url=f'rtsp://127.0.0.1:{PORT}/facetrack'
    cmd=[ffmpeg,'-hide_banner','-nostdin','-loglevel','error',
         '-rtsp_transport','tcp','-i',url,
         '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=12,
                          creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if result.returncode:
        raise RuntimeError(f'{label}: FFmpeg reader: {result.stderr[-1500:].decode(errors="replace")}')
    expected=640*360*3
    if len(result.stdout)!=expected:
        raise RuntimeError(f'{label}: frame bytes={len(result.stdout)}, expected={expected}')
    mean=float(np.frombuffer(result.stdout,dtype=np.uint8).mean())
    print(f'{label}: RTSP frame received, average RGB brightness={mean:.1f}')
    return mean

try:
    print('TEST: MediaMTX + FFmpeg, TCP 8655, one persistent RTSP stream')
    pub.start(**args)
    pid1=(pub.server.pid,pub.main_feed.proc.pid)
    print('Initial PIDs:',pid1)
    feed_frame(170)
    a=probe('CAMERA ON')
    if a<90:raise RuntimeError('First camera image is unexpectedly dark')
    pub.pause()
    feed_frame(250)   # Must be ignored while paused
    b=probe('CAMERA STOP (black stream, RTSP still alive)')
    if b>30:raise RuntimeError('Pause did not send black frames')
    pub.start(**args)
    pid2=(pub.server.pid,pub.main_feed.proc.pid)
    if pid1!=pid2:raise RuntimeError('STOP/START restarted RTSP server: old %s new %s'%(pid1,pid2))
    feed_frame(180)
    c=probe('CAMERA START (same RTSP session)')
    if c<90:raise RuntimeError('No picture after restart')
    print('\n[OK] TEST PASS. RTSP remains alive through STOP/START; processes unchanged.')
except Exception as exc:
    print('\n[ERROR]',exc)
    traceback.print_exc()
    for name in ('mediamtx_video_8655.log','ffmpeg_facetrack.log'):
        file=APP/'rtsp_runtime'/'logs'/name
        if file.is_file():
            print('\n---',name,'---')
            print(file.read_bytes()[-3000:].decode(errors='replace'))
    sys.exit(1)
finally:
    pub.stop()
