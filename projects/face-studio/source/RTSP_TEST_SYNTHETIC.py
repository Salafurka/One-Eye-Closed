"""End-to-end RTSP test using a synthetic image, independent of camera or YOLO.
Requires installed Windows MediaMTX in rtsp_runtime and imageio-ffmpeg.
"""
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import numpy as np
import cv2
from video_rtsp import VideoRTSPPublisher

APP=Path(__file__).resolve().parent
PORT=8655  # separate test port: never take down the live 8555 server

def probe(ffmpeg,url):
    cmd=[str(ffmpeg),'-hide_banner','-nostdin','-loglevel','error',
         '-rtsp_transport','tcp','-analyzeduration','1000000',
         '-i',url,'-frames:v','1','-f','null','-']
    for attempt in range(6):
        try:
            r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                             timeout=7,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if r.returncode==0:
                print('[OK] RTSP frame decoded from',url)
                return True
            print('Attempt',attempt+1,'failed:',r.stderr.decode('utf-8',errors='replace')[-350:])
        except subprocess.TimeoutExpired:
            print('Timeout probing',url)
        time.sleep(.4)
    return False

pub=VideoRTSPPublisher(APP)
try:
    pub.start(port=PORT,width=640,fps=10,portraits_enabled=True,
              max_portraits=2,portrait_size=256,portrait_fps=10,prewarm=1)
    img=np.zeros((480,640,3),np.uint8)
    img[:]=[60,95,140]
    cv2.rectangle(img,(200,100),(420,450),(0,220,30),-1)
    cv2.putText(img,'FACETRACK VIDEO TEST',(48,70),cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)
    people=[{'id':1,'box':(.31,.22,.33,.65)}]
    faces=[{'id':9,'box':(.40,.27,.16,.18)}]
    for _ in range(25):
        pub.submit(img)
        pub.submit_people(img,people,faces)
        time.sleep(.10)
    import imageio_ffmpeg
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    urls=[pub.url(),pub.atlas_url(),pub.portrait_url(1)]
    tests=[probe(ffmpeg,url.replace(':8555/',f':{PORT}/')) for url in urls]
    print('PUBLISHER:', 'active='+str(pub.active),'error='+str(pub.error),
          'slots='+str(pub.portrait_info()),'streams='+str(list(pub.feeds)))
    if not all(tests):
        raise RuntimeError('Nie wszystkie trzy strumienie RTSP odtwarzają klatki.')
    print('\n[OK] VIDEO TEST PASS: 3/3 klatki odebrane poprawnie.')
except Exception as exc:
    print('\n[BŁĄD]',str(exc))
    traceback.print_exc()
    logdir=APP/'rtsp_runtime'/'logs'
    for name in ['mediamtx_video.log','ffmpeg_facetrack.log','ffmpeg_portraits.log','ffmpeg_person1.log']:
        file=logdir/name
        if file.exists():
            print('\n--- LOG:',name,'---')
            print(file.read_bytes()[-3000:].decode('utf-8',errors='replace'))
    sys.exit(1)
finally:
    pub.stop()
