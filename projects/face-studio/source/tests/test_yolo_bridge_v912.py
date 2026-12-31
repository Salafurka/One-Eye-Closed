import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from yolo_bridge import YoloBridge

FAKE='''
import sys
from yolo_bridge import read_packet,read_exact,write_packet
while True:
    try: r=read_packet(sys.stdin.buffer)
    except EOFError: break
    if r['op']=='load':
        write_packet(sys.stdout.buffer,{'ok':True,'names':{'0':'person','67':'cell phone'}})
    else:
        h,w,c=r['shape']; data=read_exact(sys.stdin.buffer,h*w*c)
        assert len(data)==h*w*c and data[0]==19
        write_packet(sys.stdout.buffer,{'ok':True,'boxes':[[1,2,3,4,67,.85]],'keypoints':[[[1,2,.9]]]})
'''
def test_real_subprocess_pipe():
    b=YoloBridge([sys.executable,'-u','-c',FAKE])
    try:
        model=b.model('yolo11n.pt')
        assert model.names[67]=='cell phone'
        r=model.predict(np.full((8,10,3),19,np.uint8),device='cpu')[0]
        box=next(iter(r.boxes))
        assert box.xyxy[0].cpu().tolist()==[1,2,3,4]
        assert box.cls[0].item()==67
        assert r.keypoints.data.cpu().numpy().shape==(1,1,3)
    finally:b.close()
    assert b.proc.poll() is not None

def test_crash_is_reported():
    b=YoloBridge([sys.executable,'-u','-c','raise SystemExit(7)'])
    try:
        with pytest.raises(RuntimeError,match='yolo_worker.log'):b.model('yolo11n.pt')
    finally:b.close()
