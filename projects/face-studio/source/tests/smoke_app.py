"""GUI + fake YOLO smoke (no actual model/camera needed). Xvfb/Linux or Windows."""
import sys, types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
# Minimal stub for the import-only MediaPipe; no real inference occurs.
mp=types.ModuleType('mediapipe');tasks=types.ModuleType('mediapipe.tasks')
py=types.ModuleType('mediapipe.tasks.python');vis=types.ModuleType('mediapipe.tasks.python.vision')
mp.tasks=tasks;tasks.python=py;py.vision=vis
for m in (mp,tasks,py,vis):sys.modules[m.__name__]=m
import main
import tkinter as tk
root=tk.Tk();app=main.Studio(root)
root.update()
assert len(app.send_enabled)>5000
assert app.max_faces.get()=='5'
assert not any('gender' in x for x in app.send_enabled)
assert app.flags['enable_objects'].get()
assert len(app.voice_vars) == 5
assert 'rtsp_enabled' in app.flags
assert app.rtsp_port.get() == '8554'
assert app.video_port.get() == '8555'
assert 'video_rtsp_enabled' in app.flags
assert 'portraits_rtsp_enabled' in app.flags
assert app.portrait_limit.get()=='50'
assert app.portrait_prewarm.get()=='5'
initial_preview_y = app.preview.winfo_rooty()
app.face_details.set('Nowa analiza mimiki ' * 120)
app.speech_preview.set('Głos 5: ' + 'Długie zdanie narratora. ' * 70)
root.update()
assert app.preview.winfo_rooty() == initial_preview_y, (initial_preview_y, app.preview.winfo_rooty())
app.open_voice_panel()
root.update()
assert app.voice_window is not None and app.voice_window.winfo_exists()
assert app.voice_vars[4]['pitch'].get() == '5'
app.voice_window.destroy()
app.open_object_classes()
root.update()
assert hasattr(app,'class_window')
app.class_window.destroy()
# Fake YOLO boxes in COCO class numbering, with a person and four items.
class Arr:
    def __init__(self,x):self.x=x
    def cpu(self):return self
    def tolist(self):return self.x
class Cell:
    def __init__(self,value):self.value=value
    def item(self):return self.value
class Row:
    def __init__(self,cid):
        self.cls=[Cell(cid)];self.conf=[Cell(.8)];self.xyxy=[Arr([10,20,100,200])]
class FakeYOLO:
    def __init__(self):self.kw=None
    def predict(self,img,**kw):
        self.kw=kw
        return [types.SimpleNamespace(boxes=[Row(cid) for cid in (0,41,56,57,67)])]
app.overlay={k:False for k in app.overlay}
options={'enable_people':True,'enable_objects':True,'enable_contact':False,
         'object_classes':[41,56,57,67],'yolo_imgsz':960,'confidence':.25}
worker=main.VisionWorker(app,'0',options)
worker.yolo=FakeYOLO()
import numpy as np
assert worker.run_yolo(np.zeros((360,640,3),dtype=np.uint8),now=2.0)
assert worker.yolo.kw['classes']==[0,41,56,57,67]
assert len(worker.last_people)==1
assert sum(worker.class_counts.values())==4
assert worker.class_counts[67]==1
assert worker.class_counts[41]==1
worker.face_detector=None
output,vals,summary=worker.process(np.zeros((360,640,3),dtype=np.uint8))
assert vals['cell_phone_count']==1 and vals['chair_count']==1
assert vals['couch_count']==1 and vals['cup_count']==1
assert vals['cell_phone_detected']==1 and vals['cell_phone_enter']==1
assert vals['people_count']==1 and vals['object_count']==4
# Check 50 face slots and basic expression values from simulated MediaPipe output.
from vision_utils import features
f=features({'mouthSmileLeft':.9,'mouthSmileRight':.9})
worker.detect_faces=lambda image,now:[{'id':i+1,'box':(.01,.01,.01,.01),
    'features':f,'raw':{'mouthSmileLeft':.9,'mouthSmileRight':.9},
    'landmarks':[],'expression_code':1,'expression':'smile'} for i in range(50)]
output,vals,summary=worker.process(np.zeros((360,640,3),dtype=np.uint8))
assert vals['face_count']==50 and vals['face50_visible']==1
assert vals['face50_smile']>.8 and vals['face50_id']==50
print('GUI + COCO-80 fake model + OSC values: OK')
app.close()
