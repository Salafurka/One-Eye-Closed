import torch, torchvision
import numpy as np, cv2, ultralytics
# Exercise native DLLs and torchvision operators, not just imports.
x=torch.tensor([[0.,0.,4.,4.],[0.,0.,4.,4.]])
assert len(torchvision.ops.nms(x,torch.tensor([.9,.8]),.5))==1
print('YOLO OK',ultralytics.__version__,'torch',torch.__version__,'CUDA available',torch.cuda.is_available())

if '--models' in __import__('sys').argv:
    from ultralytics import YOLO
    from pathlib import Path
    for name in ('yolo11n.pt','yolo11n-pose.pt'):
        path=Path(__file__).resolve().parent/name
        model=YOLO(str(path) if path.is_file() else name)
        device=0 if torch.cuda.is_available() else 'cpu'
        result=model.predict(np.zeros((320,320,3),dtype=np.uint8),imgsz=320,device=device,verbose=False)
        assert len(result)==1
        print('Model OK:',name)
