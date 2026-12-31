"""Worker launched only by the main application; all model logs go to stderr."""
import os, sys, traceback
from pathlib import Path
# Keep the protocol on a separate descriptor; redirect library/native stdout.
protocol = os.fdopen(os.dup(sys.stdout.fileno()),'wb',buffering=0)
os.dup2(sys.stderr.fileno(),sys.stdout.fileno())
if os.name=='nt':
    import msvcrt
    msvcrt.setmode(protocol.fileno(),os.O_BINARY)
    msvcrt.setmode(sys.stdin.fileno(),os.O_BINARY)
import torch
from yolo_bridge import read_packet, write_packet, read_exact
import numpy as np
APP=Path(__file__).resolve().parent
os.environ.setdefault('YOLO_CONFIG_DIR',str(APP/'.yolo_config'))

def main():
    from ultralytics import YOLO
    models={}
    device=0 if torch.cuda.is_available() else 'cpu'
    print('YOLO device:',device, 'torch:',torch.__version__,file=sys.stderr,flush=True)
    while True:
        try: req=read_packet(sys.stdin.buffer)
        except EOFError: return
        try:
            name=req['model']
            if name not in ('yolo11n.pt','yolo11s.pt','yolo11m.pt','yolo11n-pose.pt'): raise ValueError('Unsupported model')
            if req['op']=='load':
                if name not in models:
                    path=APP/name
                    models[name]=YOLO(str(path) if path.exists() else name)
                write_packet(protocol,{'ok':True,'names':models[name].names,'device':device})
            elif req['op']=='predict':
                h,w,c=map(int,req['shape'])
                if not (0<h<=4096 and 0<w<=4096 and c==3): raise ValueError('Invalid image dimensions')
                img=np.frombuffer(read_exact(sys.stdin.buffer,h*w*c),dtype=np.uint8).reshape(h,w,c).copy()
                result=models[name].predict(img,device=device,**req['opts'])[0]
                boxes=result.boxes
                rows=[] if boxes is None else np.column_stack((boxes.xyxy.cpu().numpy(),boxes.cls.cpu().numpy(),boxes.conf.cpu().numpy())).tolist()
                kp=None if result.keypoints is None else result.keypoints.data.cpu().numpy().tolist()
                write_packet(protocol,{'ok':True,'boxes':rows,'keypoints':kp})
            else: raise ValueError('Unknown operation')
        except Exception as exc:
            traceback.print_exc(file=sys.stderr)
            write_packet(protocol,{'ok':False,'error':str(exc)})

if __name__=='__main__': main()
