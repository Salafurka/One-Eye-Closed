"""FaceTrack Studio v9.1 — by Salafurka. Webcam/RTSP, MediaPipe, COCO-80 YOLO, OSC.
Expression descriptors do NOT establish emotion. Age is only an experimental estimate.
'Possible contact' is a 2-D pose proximity heuristic, not proof of touch.
"""
from __future__ import annotations
import json
import math
import os
from pathlib import Path
import queue
import socket
import struct
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser

os.environ.setdefault('OPENCV_FFMPEG_CAPTURE_OPTIONS','rtsp_transport;tcp')
os.environ.setdefault('YOLO_CONFIG_DIR',str(Path(__file__).resolve().parent / '.yolo_config'))
import mediapipe as mp
import cv2
from yolo_bridge import YoloBridge
from overlay_labels import draw_face_labels
from blob_overlay import paint_blob
from video_rtsp import VideoRTSPPublisher
import numpy as np
from PIL import Image,ImageTk
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

from speech_engine import (SpeechService, installed_voices, GENDER_FREE_DEFAULT,
                           SYSTEM_DEFAULT, VOICE_COUNT, default_voice,
                           DEFAULT_DEVICE, available_audio_devices)

from vision_utils import (
    BLENDSHAPES, EXPRESSIONS, FACE_OVAL, FACE_KEYS, PERSON_KEYS, OBJECT_KEYS,
    GLOBAL_KEYS, MAX_FACES, MAX_PERSONS, MAX_OBJECTS, AGE_BUCKETS,
    EXPRESSION_RANK, EXPRESSION_TRIGGERS, FEATURES_PL,
    COCO_CLASSES, COCO_LABEL_PL, object_class_channels, class_filter_ids,
    features, expression_label, StableTracking, close_pairs,
    possible_contact_pairs, Hysteresis, sanitize,
)

APP=Path(__file__).resolve().parent
FACE_MODEL=APP/'face_landmarker.task'
AGE_DIR=APP/'models'
CONF=APP/'settings.json'
ICON=APP/'ghost.ico'
C_BG='#10151B';C_PANEL='#1B232C';C_ENTRY='#283541';C_TEXT='#E9F5F8'
C_MUTED='#99AFB7';C_ACCENT='#39E0CE';C_WARN='#E7BA77';C_BAD='#F18E8E'


def osc_str(value):
    b=str(value).encode('utf-8')+b'\x00'
    return b + b'\x00' * (-len(b)%4)


class OscSender:
    def __init__(self):
        self.socket=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.host='127.0.0.1';self.port=9000;self.error=''
        self.lock=threading.Lock()
    def configure(self,host,port):
        self.host=host;self.port=port
    def send(self,key,value):
        try:
            data=osc_str('/'+key)+osc_str(',f')+struct.pack('>f',float(value))
            with self.lock:self.socket.sendto(data,(self.host,self.port))
            self.error=''
        except (OSError,ValueError,OverflowError) as e:self.error=str(e)
    def send_text(self,key,value,port=None):
        try:
            data=osc_str('/'+key)+osc_str(',s')+osc_str(value)
            with self.lock:self.socket.sendto(data,(self.host,int(port if port is not None else self.port)))
            self.error=''
        except OSError as e:self.error=str(e)
    def close(self):self.socket.close()


def output_catalog():
    """Each checkbox maps to an actual outgoing OSC address, including each slot."""
    items=[]
    def add(group,key,default=False):items.append((group,key,default))
    defaults={'face_count','face_detected','people_count','person_detected',
              'people_close','possible_contact','contact_start','contact_end',
              'face_enter','face_exit','person_enter','person_exit','smile_trigger',
              'blink_trigger','person_count_changed'}
    for k in GLOBAL_KEYS:add('01 · Global / Events',k,k in defaults or k in {'speech_seq','speech_active','speech_playing','speech_duration'})
    add('01b · Auto voices', 'auto_voice_count', True)
    for i in range(1, 16):
        for suffix in ('seq','active','playing','duration'):
            add(f'01b · Speech / Voice {i}',f'voice{i}_speech_{suffix}',True)
        for k in ('assigned','present','person_id','face_id','face_visible','x','y','expression_code')+tuple(EXPRESSIONS):
            add(f'01c · Auto / Voice {i}',f'voice{i}_{k}',
                k in ('assigned','present','person_id','face_id','face_visible','x','y','smile','sad_like','angry_like','surprise'))
    for k in EXPRESSIONS:add('02 · Facial expressions (max z twarzy)',k,k in {'smile','sad_like','angry_like','surprise','fear_like','disgust_like','blink','mouth_open'})
    for k in BLENDSHAPES:add('03 · 52 Blendshapes (max)', 'bs_'+k,False)
    for n in range(1,MAX_FACES+1):
        for k in FACE_KEYS+EXPRESSIONS+['bs_'+x for x in BLENDSHAPES]:
            add(f'04 · Face {n}',f'face{n}_{k}',n==1 and k in {'visible','id','x','y','smile','blink','surprise'})
    for n in range(1,MAX_PERSONS+1):
        for k in PERSON_KEYS:
            add(f'05 · Person {n}',f'person{n}_{k}',n==1 and k in {'visible','id','x','y'})
    for n in range(1,51):
        for k in ('visible','person_id','face_id','stream_active'):
            add(f'05b · Portrait RTSP {n}',f'portrait{n}_{k}',
                n<=5 and k in ('visible','person_id','face_id'))
    for n in range(1,MAX_OBJECTS+1):
        for k in OBJECT_KEYS:add(f'06 · Object {n}',f'object{n}_{k}',False)
    for cid, key in object_class_channels():
        for suffix in ('count','detected','enter','exit'):
            add('07 · COCO: '+COCO_CLASSES[cid],f'{key}_{suffix}',
                key in ('cell_phone','chair','couch','cup') and suffix in ('count','detected'))
    return items


class AgeEstimator:
    """Optional older Caffe age-group classifier. Not a precise age estimate."""
    def __init__(self):self.age=None
    def load(self):
        ap=AGE_DIR/'age_deploy.prototxt';am=AGE_DIR/'age_net.caffemodel'
        if not all(x.exists() and x.stat().st_size>1000 for x in (ap,am)):
            raise RuntimeError('Brak modelu wieku. Uruchom POBIERZ_WIEK.bat.')
        self.age=cv2.dnn.readNetFromCaffe(str(ap),str(am))
    def estimate(self,frame,box):
        h,w=frame.shape[:2];x,y,bw,bh=box
        x1=max(0,int((x-.04)*w));y1=max(0,int((y-.04)*h))
        x2=min(w,int((x+bw+.04)*w));y2=min(h,int((y+bh+.04)*h))
        roi=frame[y1:y2,x1:x2]
        if roi.size<64:return {}
        blob=cv2.dnn.blobFromImage(roi,1.0,(227,227),
                  (78.4263377603,87.7689143744,114.895847746),swapRB=False)
        self.age.setInput(blob)
        result=self.age.forward().ravel()
        return {'age_group':float(np.argmax(result)+1),
                'age_confidence':float(np.max(result))}


class VisionWorker:
    def __init__(self,app,source,opts):
        self.app=app;self.source=source;self.opts=opts.copy()
        self.stop_evt=threading.Event()
        self.thread=None
        self.cap_thread=None
        self.lock=threading.Lock();self.frame=None;self.frame_serial=0
        self.face_tracker=StableTracking(threshold=.19)
        self.person_tracker=StableTracking(threshold=.25)
        self.face_detector=None;self.yolo=None;self.pose_yolo=None;self.age_model=None
        self.last_people=[];self.last_objects=[];self.last_poses=[]
        self.last_yolo=-1e9;self.last_pose=-1e9;self.last_age=-1e9
        self.age_cache={}
        self.face_count_prev=0;self.person_count_prev=0;self.object_count_prev=0
        self.class_count_prev={cid:0 for cid in range(1,len(COCO_CLASSES))}
        self.class_counts={cid:0 for cid in range(1,len(COCO_CLASSES))}
        self.yolo_device='cpu';self.yolo_bridge=None;self.yolo_error=''
        self.close_gate=Hysteresis(2,3);self.contact_gate=Hysteresis(2,3)
        self.smile_prev=False;self.blink_prev=False;self.last_ts=0
        self.expression_gates={key:Hysteresis(2,3) for key in EXPRESSION_TRIGGERS if key!='smile'}
        self.last_sent=0;self.yolo_ready=False;self.face_ready=False
        self.camera_error=''
        self.status='Starting analysis engines...';self.processed=0

    def start(self):
        self.thread=threading.Thread(target=self.run,daemon=True)
        self.thread.start()
    def stop(self):
        self.stop_evt.set()
        if self.yolo_bridge:self.yolo_bridge.close()

    def capture(self):
        cap=None
        try:
            source=int(self.source) if self.source.isdigit() else self.source
            if isinstance(source,int):
                cap=cv2.VideoCapture(source, cv2.CAP_DSHOW if os.name=='nt' else cv2.CAP_ANY)
            else:cap=cv2.VideoCapture(source,cv2.CAP_FFMPEG)
            if not cap.isOpened():raise RuntimeError('Cannot open camera. Check IP, RTSP or webcam index.')
            cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
            if isinstance(source,int):
                cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720)
            fails=0
            while not self.stop_evt.is_set():
                ok,img=cap.read()
                if not ok or img is None:
                    fails+=1
                    if fails>60:raise RuntimeError('RTSP/USB stream disconnected.')
                    time.sleep(.06);continue
                fails=0
                with self.lock:self.frame=img;self.frame_serial+=1
        except Exception as e:self.camera_error=str(e)
        finally:
            if cap is not None:cap.release()

    def init_models(self):
        if self.opts.get('enable_faces'):
            if not FACE_MODEL.exists():raise RuntimeError('Brak face_landmarker.task. Uruchom INSTALL.bat.')
            self.face_detector=vision.FaceLandmarker.create_from_options(
                vision.FaceLandmarkerOptions(
                    base_options=mp_python.BaseOptions(model_asset_path=str(FACE_MODEL)),
                    running_mode=vision.RunningMode.VIDEO,num_faces=int(self.opts.get('max_faces',5)),
                    output_face_blendshapes=True,min_tracking_confidence=.5,
                    min_face_detection_confidence=.5,min_face_presence_confidence=.5))
            self.face_ready=True
        if self.opts.get('enable_people') or self.opts.get('enable_objects') or self.opts.get('enable_contact'):
            try:
                self.status='Loading isolated YOLO COCO-80 (first run may download a model)...'
                model_name=self.opts.get('yolo_model','yolo11n.pt')
                self.yolo_bridge=YoloBridge()
                self.yolo=self.yolo_bridge.model(model_name)
                if self.opts.get('enable_contact'):
                    self.pose_yolo=self.yolo_bridge.model('yolo11n-pose.pt')
                self.yolo_ready=True
            except Exception as exc:
                self.disable_yolo(exc)
        if self.opts.get('enable_age'):
            if not self.face_ready:raise RuntimeError('Wiek wymaga Face Tracking.')
            self.age_model=AgeEstimator();self.age_model.load()

    def disable_yolo(self, exc):
        if self.yolo_bridge:self.yolo_bridge.close()
        self.yolo=None;self.pose_yolo=None;self.yolo_ready=False
        self.yolo_error=str(exc)
        self.last_people=[];self.last_objects=[];self.last_poses=[]
        self.class_counts={cid:0 for cid in range(1,len(COCO_CLASSES))}
        self.close_gate=Hysteresis(2,3);self.contact_gate=Hysteresis(2,3)
        self.app.events.put(('status','YOLO unavailable; face tracking continues. '+self.yolo_error))

    def run(self):
        try:
            self.init_models()
            if self.stop_evt.is_set():return
            self.status='Connecting to camera...'
            self.cap_thread=threading.Thread(target=self.capture,daemon=True)
            self.cap_thread.start()
            last_serial=-1;last_frame=time.monotonic()
            while not self.stop_evt.is_set():
                if self.camera_error:raise RuntimeError(self.camera_error)
                with self.lock:
                    serial=self.frame_serial
                    frame=self.frame.copy() if serial!=last_serial and self.frame is not None else None
                if frame is None:
                    if time.monotonic()-last_frame>3.5 and last_serial>=0:
                        self.app.events.put(('status','No new RTSP frames...'))
                    time.sleep(.018);continue
                last_serial=serial;last_frame=time.monotonic()
                img,values,summary=self.process(frame)
                self.app.video_stream.submit(img)  # annotated output; no Tapo RTSP in TD
                self.processed+=1
                if time.monotonic()-self.last_sent > .045:
                    self.app.send_values(values)
                    self.last_sent=time.monotonic()
                # UI queue is latest-only; discard stale previews.
                try:
                    while True:self.app.previews.get_nowait()
                except queue.Empty:pass
                self.app.previews.put((img,summary))
            self.status='Stopped'
        except Exception as e:
            self.status='ERROR: '+str(e)
            self.app.events.put(('error',str(e)))
        finally:
            self.stop_evt.set()
            if self.face_detector:self.face_detector.close()
            self.face_detector=None
            if self.yolo_bridge:self.yolo_bridge.close()

    def run_yolo(self,img,now):
        if self.yolo is None or now-self.last_yolo<max(.10,float(self.opts.get('yolo_interval',.35))):
            return False
        self.last_yolo=now
        need_people=bool(self.opts.get('enable_people') or self.opts.get('enable_contact'))
        classes=class_filter_ids(need_people,self.opts.get('enable_objects'),
                                 self.opts.get('object_classes',[]))
        if not classes:
            self.last_people=[];self.last_objects=[]
            self.class_counts={cid:0 for cid in range(1,len(COCO_CLASSES))}
            return True
        imgsz=int(self.opts.get('yolo_imgsz',960))
        result=self.yolo.predict(img,imgsz=imgsz,conf=float(self.opts.get('confidence',.25)),
               classes=classes,max_det=300,verbose=False,device=self.yolo_device)[0]
        ih,iw=img.shape[:2]
        persons=[];objects=[]
        counts={cid:0 for cid in range(1,len(COCO_CLASSES))}
        for box in result.boxes:
            x1,y1,x2,y2=[float(v) for v in box.xyxy[0].cpu().tolist()]
            cid=int(box.cls[0].item());confidence=float(box.conf[0].item())
            bbox=(max(0,x1/iw),max(0,y1/ih),min(1,(x2-x1)/iw),min(1,(y2-y1)/ih))
            item={'box':bbox,'class_id':cid,'confidence':confidence}
            if cid==0:persons.append(item)
            elif cid in counts:
                counts[cid]+=1;objects.append(item)
        if need_people:
            self.last_people=self.person_tracker.assign(persons[:MAX_PERSONS],now)
        else:self.last_people=[]
        # Object slots show up to 100 results. Per-class counters use ALL results.
        self.last_objects=objects[:MAX_OBJECTS]
        self.class_counts=counts
        return True

    def run_pose(self,img,now):
        if self.pose_yolo is None or now-self.last_pose<.32:return False
        self.last_pose=now
        result=self.pose_yolo.predict(img,imgsz=int(self.opts.get('yolo_imgsz',960)),
                       conf=.35,verbose=False,device=self.yolo_device)[0]
        ih,iw=img.shape[:2];poses=[]
        if result.keypoints is None:return True
        pts=result.keypoints.data.cpu().numpy()
        boxes=result.boxes.xyxy.cpu().numpy()
        for i,b in enumerate(boxes):
            x1,y1,x2,y2=map(float,b)
            box=(x1/iw,y1/ih,(x2-x1)/iw,(y2-y1)/ih)
            best=None;distance=.28
            cx=x1/iw+(x2-x1)/(2*iw);cy=y1/ih+(y2-y1)/(2*ih)
            for p in self.last_people:
                px,py,pw,ph=p['box'];d=math.hypot(cx-(px+pw/2),cy-(py+ph/2))
                if d<distance:best=p['id'];distance=d
            if best is None:continue
            keypoints=[]
            for p in pts[i]:
                v=float(p[2]) if len(p)>2 else 1.0
                keypoints.append((float(p[0])/iw,float(p[1])/ih,v))
            poses.append({'id':best,'box':box,'keypoints':keypoints})
        self.last_poses=poses
        return True

    def detect_faces(self,img,now):
        if self.face_detector is None:return []
        rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
        mp_img=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb))
        ts=max(int(now*1000),self.last_ts+1);self.last_ts=ts
        result=self.face_detector.detect_for_video(mp_img,ts)
        found=[]
        for idx,lm in enumerate(result.face_landmarks):
            xx=[p.x for p in lm];yy=[p.y for p in lm]
            x1=max(0,min(xx));x2=min(1,max(xx));y1=max(0,min(yy));y2=min(1,max(yy))
            dx=(x2-x1)*.13;dy=(y2-y1)*.11
            x1=max(0,x1-dx);y1=max(0,y1-dy)
            x2=min(1,x2+dx*2);y2=min(1,y2+dy*2)
            raw={cat.category_name:float(cat.score) for cat in result.face_blendshapes[idx]} if idx<len(result.face_blendshapes) else {}
            feat=features(raw);exp,code=expression_label(feat)
            found.append({'box':(x1,y1,x2-x1,y2-y1),'landmarks':lm,'raw':raw,'features':feat,
                          'expression':exp,'expression_code':code})
        found=self.face_tracker.assign(found,now)
        if self.age_model and now-self.last_age>1.8:
            self.last_age=now
            for d in found[:12]:
                try:self.age_cache[d['id']]=self.age_model.estimate(img,d['box'])
                except Exception:self.age_cache[d['id']]={}
        for d in found:d.update(self.age_cache.get(d['id'],{}))
        return found

    def process(self,img):
        H,W=img.shape[:2]
        max_width=int(self.opts.get('analysis_width',1280))
        if W>max_width:
            img=cv2.resize(img,(max_width,max(1,int(H*max_width/W))),interpolation=cv2.INTER_AREA)
        now=time.monotonic()
        face=self.detect_faces(img,now)
        try:
            ran_yolo=self.run_yolo(img,now)
            ran_pose=self.run_pose(img,now)
        except Exception as exc:
            if not self.stop_evt.is_set():self.disable_yolo(exc)
            ran_yolo=ran_pose=False
        persons=self.last_people;objects=self.last_objects
        close=close_pairs(persons) if self.yolo_ready else []
        contact=possible_contact_pairs(self.last_poses) if self.pose_yolo else []
        if ran_yolo:
            close_state,close_start,close_end=self.close_gate.update(bool(close))
        else:close_state=self.close_gate.value;close_start=close_end=0
        if ran_pose:
            contact_state,contact_start,contact_end=self.contact_gate.update(bool(contact))
        else:contact_state=self.contact_gate.value;contact_start=contact_end=0
        face_count=len(face)
        people_count=len(persons)
        object_count=sum(self.class_counts.values()) if self.opts.get('enable_objects') else 0
        smile=any(f['features'].get('smile',0)>.42 for f in face)
        blink=any(f['features'].get('blink',0)>.64 for f in face)
        glob={
            'face_count':face_count,'face_detected':int(face_count>0),
            'people_count':people_count,'person_detected':int(people_count>0),
            'object_count':object_count,'people_close':int(close_state),
            'possible_contact':int(contact_state),'contact_pair_count':len(contact),
            'contact_confidence':max((c[2] for c in contact),default=0),
            'contact_person_a':max(contact,key=lambda c:c[2])[0] if contact else 0,
            'contact_person_b':max(contact,key=lambda c:c[2])[1] if contact else 0,
            'close_person_a':max(close,key=lambda c:c[2])[0] if close else 0,
            'close_person_b':max(close,key=lambda c:c[2])[1] if close else 0,
            'face_enter':int(face_count>self.face_count_prev),'face_exit':int(face_count<self.face_count_prev),
            'person_enter':int(ran_yolo and people_count>self.person_count_prev),
            'person_exit':int(ran_yolo and people_count<self.person_count_prev),
            'person_count_changed':int(ran_yolo and people_count!=self.person_count_prev),
            'first_person_enter':int(ran_yolo and people_count>0 and self.person_count_prev==0),
            'last_person_exit':int(ran_yolo and people_count==0 and self.person_count_prev>0),
            'close_start':close_start,'close_end':close_end,
            'contact_start':contact_start,'contact_end':contact_end,
            'smile_trigger':int(smile and not self.smile_prev),
            'blink_trigger':int(blink and not self.blink_prev),
            'object_appeared':int(ran_yolo and object_count>self.object_count_prev),
        }
        for k,gate in self.expression_gates.items():
            threshold={'sad_like':.31,'angry_like':.34,'fear_like':.34,'disgust_like':.4,
                       'surprise':.34,'laugh_like':.42,'smirk_like':.48}.get(k,.38)
            _,on,_=gate.update(any(d['features'].get(k,0)>threshold for d in face))
            glob[k+'_trigger']=on
        self.face_count_prev=face_count
        if ran_yolo:self.person_count_prev=people_count;self.object_count_prev=object_count
        self.smile_prev=smile;self.blink_prev=blink
        vals=glob.copy()
        for cid,key in object_class_channels():
            count=self.class_counts.get(cid,0) if self.opts.get('enable_objects') else 0
            prev=self.class_count_prev.get(cid,0)
            vals[key+'_count']=count
            vals[key+'_detected']=int(count>0)
            vals[key+'_enter']=int(bool(ran_yolo) and count>prev)
            vals[key+'_exit']=int(bool(ran_yolo) and count<prev)
            if ran_yolo:self.class_count_prev[cid]=count
        for k in EXPRESSIONS:vals[k]=max((d['features'].get(k,0) for d in face),default=0)
        for k in BLENDSHAPES:vals['bs_'+k]=max((d['raw'].get(k,0) for d in face),default=0)
        for slot in range(1,MAX_FACES+1):
            d=face[slot-1] if slot<=len(face) else None
            data={}
            if d:
                x,y,w,h=d['box']
                data={'visible':1,'id':d['id'],'x':x+w/2,'y':y+h/2,'w':w,'h':h,
                      'age_group':d.get('age_group',0),'age_confidence':d.get('age_confidence',0),
                      'expression_code':d['expression_code']}
                data.update(d['features']);data.update({'bs_'+k:d['raw'].get(k,0) for k in BLENDSHAPES})
            for k in FACE_KEYS+EXPRESSIONS+['bs_'+key for key in BLENDSHAPES]:
                vals[f'face{slot}_{k}']=data.get(k,0)
        for typ,items,fields,number in (
            ('person',persons,PERSON_KEYS,MAX_PERSONS),
            ('object',objects,OBJECT_KEYS,MAX_OBJECTS)):
            for slot in range(1,number+1):
                d=items[slot-1] if slot<=len(items) else None
                data={}
                if d:
                    x,y,w,h=d['box'];data={'visible':1,'id':d.get('id',0),'class_id':d.get('class_id',0),
                                              'confidence':d.get('confidence',0),'x':x+w/2,'y':y+h/2,'w':w,'h':h}
                for key in fields:vals[f'{typ}{slot}_{key}']=data.get(key,0)
        # TTS receives a snapshot of visible results; audio processing stays off the vision thread.
        self.app.speech.observe(glob,face,self.class_counts,persons)
        # Crops are made from the original clean frame (not the annotated TOP).
        # The portrait-composer thread handles cropping/FFmpeg asynchronously.
        self.app.video_stream.submit_people(img,persons,face,objects)
        for slot,info in self.app.video_stream.portrait_info().items():
            for key in ('visible','person_id','face_id'):
                vals[f'portrait{slot}_{key}']=info[key]
        for slot in list(self.app.video_stream.feeds):
            vals[f'portrait{slot}_stream_active']=1
        self.last_face_details=self.summarize_faces(face)
        out=self.draw(img,face,persons,objects,contact,glob)
        counts=self.class_counts
        summary=(f'FACES {face_count} / {self.opts.get("max_faces",5)}  |  PEOPLE {people_count}'
               f'  |  OBJECTS {object_count}  |  PHONE {counts.get(67,0)}'
               f'  |  CHAIR {counts.get(56,0)}  |  COUCH {counts.get(57,0)}'
               f'  |  CUP {counts.get(41,0)}  |  CONTACT? {int(contact_state)}')
        self.status='RTSP/USB OK | MediaPipe '+('ON' if self.face_ready else 'OFF')+ ' | YOLO '+('ON' if self.yolo_ready else ('ERROR: '+self.yolo_error if self.yolo_error else 'OFF'))
        return out,vals,summary

    def summarize_faces(self,faces):
        if not faces:return 'No faces detected.'
        bits=[]
        for i,d in enumerate(faces[:8],1):
            fs=d['features']
            top=sorted(((k,fs.get(k,0)) for k in EXPRESSION_RANK),
                       key=lambda kv:kv[1],reverse=True)[:4]
            top=[f'{key}={score:.2f}' for key,score in top if score>.15]
            bits.append(f'Face {i} (ID {d["id"]}): '+(', '.join(top) if top else 'neutral / ambiguous'))
        if len(faces)>8:bits.append(f'... and {len(faces)-8} more faces (all data available via OSC).')
        return '   |   '.join(bits)

    def draw(self,img,faces,persons,objects,contacts,glob):
        opts=self.app.overlay.copy()
        styles=self.app.style.copy()
        def rgb(key,default):
            c=styles.get(key,default).lstrip('#')
            try:return (int(c[4:6],16),int(c[2:4],16),int(c[0:2],16))
            except (ValueError,IndexError):return (100,220,220)
        def safe_thick(key,default=2):
            try:return max(1,min(12,int(styles.get(key,default))))
            except (TypeError,ValueError):return default
        th_face=safe_thick('face_thickness')
        th_person=safe_thick('person_thickness')
        th_object=safe_thick('object_thickness')
        h,w=img.shape[:2];out=img.copy()
        face_labels=[]
        if opts.get('blob'):
            for d in faces:
                lm=d.get('landmarks') or []
                pts=[]
                if len(lm)>max(FACE_OVAL):
                    pts=[(lm[i].x*w,lm[i].y*h) for i in FACE_OVAL]
                bx,by,bw,bh=d['box']
                paint_blob(out,pts,rgb('blob_color','#1edc96'),
                           styles.get('blob_opacity',27),
                           (bx*w,by*h,(bx+bw)*w,(by+bh)*h))
        for d in faces:
            lm=d['landmarks'];x,y,bw,bh=d['box'];x1=int(x*w);y1=int(y*h)
            if opts.get('outline') and len(lm)>max(FACE_OVAL):
                pts=np.array([(int(lm[i].x*w),int(lm[i].y*h)) for i in FACE_OVAL],np.int32)
                cv2.polylines(out,[pts],True,rgb('face_color','#41c8ff'),th_face,cv2.LINE_AA)
            if opts.get('mesh'):
                for p in lm[::3]:cv2.circle(out,(int(p.x*w),int(p.y*h)),1,rgb('mesh_color','#41e0d0'),-1)
            if opts.get('face_boxes') or opts.get('face_labels'):
                if opts.get('face_boxes'):
                    cv2.rectangle(out,(x1,y1),(int((x+bw)*w),int((y+bh)*h)),rgb('face_color','#41c8ff'),th_face)
                if opts.get('face_labels'):
                    top=sorted(((k,d['features'].get(k,0)) for k in EXPRESSION_RANK),
                               key=lambda x:x[1],reverse=True)[:2]
                    labels=' + '.join(f'{k}:{n:.2f}' for k,n in top if n>.22)
                    label=f'F{d["id"]} {labels or "neutral"}'
                    face_labels.append((d['id'],x1,y1,int((x+bw)*w),int((y+bh)*h),label))
        if opts.get('person_boxes'):
            for p in persons:
                x,y,bw,bh=p['box'];a=(int(x*w),int(y*h));b=(int((x+bw)*w),int((y+bh)*h))
                cv2.rectangle(out,a,b,rgb('person_color','#2ddc46'),th_person)
                if opts.get('person_labels'):
                    cv2.putText(out,f'PERSON {p["id"]}',(a[0],max(20,a[1]-7)),cv2.FONT_HERSHEY_SIMPLEX,.52,rgb('person_color','#2ddc46'),1,cv2.LINE_AA)
        if opts.get('object_boxes'):
            for o in objects:
                x,y,bw,bh=o['box'];a=(int(x*w),int(y*h));b=(int((x+bw)*w),int((y+bh)*h))
                cv2.rectangle(out,a,b,rgb('object_color','#fa9132'),th_object)
                if opts.get('object_labels'):
                    name=str(self.yolo.names.get(o['class_id'],o['class_id'])) if self.yolo else str(o['class_id'])
                    cv2.putText(out,f'{name} {o["confidence"]:.2f}',(a[0],min(h-8,a[1]+16)),
                                cv2.FONT_HERSHEY_SIMPLEX,.46,rgb('object_color','#fa9132'),1,cv2.LINE_AA)
        if opts.get('pose'):
            for pose in self.last_poses:
                for idx,(px,py,c) in enumerate(pose['keypoints']):
                    if c>.5:cv2.circle(out,(int(px*w),int(py*h)),3,(145,90,255) if idx in (9,10) else (200,165,255),-1)
        if opts.get('voice_labels'):
            for slot, assignment in self.app.speech.get_auto_assignments().items():
                if assignment['present']:
                    px, py = int(assignment['x']*w), int(assignment['y']*h)
                    tag = f'VOICE {slot} | PERSON {assignment["person_id"] or "FACE"}'
                    cv2.putText(out, tag, (max(5, px-50), max(58, py-34)),
                                cv2.FONT_HERSHEY_SIMPLEX,.53,rgb('voice_color','#39e0ce'),1,cv2.LINE_AA)
        draw_face_labels(out,face_labels,top_reserved=(40 if opts.get('hud') else 0))
        if opts.get('hud'):
            cv2.rectangle(out,(0,0),(min(w,530),36),(20,25,31),-1)
            label=f'FACES {glob["face_count"]} | PEOPLE {glob["people_count"]} | OBJECTS {glob["object_count"]}'
            cv2.putText(out,label,(12,25),cv2.FONT_HERSHEY_SIMPLEX,.56,(66,224,205),2,cv2.LINE_AA)
            if glob['possible_contact']:
                cv2.putText(out,'POSSIBLE CONTACT (2D)',(12,min(h-10,62)),cv2.FONT_HERSHEY_SIMPLEX,.6,(80,100,255),2)
        return out


class Studio:
    def __init__(self,root):
        self.root=root;root.title('FaceTrack Studio v9.1.2 - by Salafurka');root.geometry('1660x920')
        root.minsize(1130,710);root.configure(bg=C_BG)
        if ICON.exists():
            try:root.iconbitmap(str(ICON))
            except tk.TclError:pass
        self.settings=self.read_settings()
        self.send_catalog=output_catalog()
        saved=self.settings.get('send',{})
        self.send_enabled={key:bool(saved.get(key,default)) for _,key,default in self.send_catalog}
        self.send_lock=threading.Lock()
        self.osc=OscSender()
        self.speech=SpeechService(self,APP/'speech_audio')
        self.video_stream=VideoRTSPPublisher(APP)
        self.previews=queue.Queue(maxsize=2);self.events=queue.Queue()
        self.worker=None;self.last_photo=None
        self.overlay={}
        self.source=tk.StringVar(value='0')
        self.host=tk.StringVar(value=self.settings.get('host','127.0.0.1'))
        self.port=tk.StringVar(value=str(self.settings.get('port','9000')))
        self.max_faces=tk.StringVar(value=str(self.settings.get('max_faces','5')))
        self.confidence=tk.StringVar(value=str(self.settings.get('confidence','0.25')))
        self.period=tk.StringVar(value=str(self.settings.get('yolo_interval','0.35')))
        self.tts_http_port=tk.StringVar(value=str(self.settings.get('tts_http_port','8765')))
        self.tts_text_port=tk.StringVar(value=str(self.settings.get('tts_text_port','9001')))
        self.fast_reactions=tk.BooleanVar(value=bool(self.settings.get('fast_reactions',True)))
        self.reaction_cooldown=tk.StringVar(value=str(self.settings.get('reaction_cooldown', '0.65')))
        self.speech_preview=tk.StringVar(value='15-voice synthesis disabled.')
        self.rtsp_status=tk.StringVar(value='RTSP: nieaktywne')
        self.video_status=tk.StringVar(value='VIDEO RTSP: disabled')
        self.video_port=tk.StringVar(value=str(self.settings.get('video_rtsp_port','8555')))
        self.video_width=tk.StringVar(value=str(self.settings.get('video_rtsp_width','960')))
        self.video_fps=tk.StringVar(value=str(self.settings.get('video_rtsp_fps','15')))
        self.portrait_limit=tk.StringVar(value=str(self.settings.get('portrait_limit','50')))
        self.portrait_size=tk.StringVar(value=str(self.settings.get('portrait_size','256')))
        self.portrait_width=tk.StringVar(value=str(self.settings.get('portrait_width',self.settings.get('portrait_size','256'))))
        self.portrait_height=tk.StringVar(value=str(self.settings.get('portrait_height',self.settings.get('portrait_size','256'))))
        self.portrait_overlay_slots={str(i):{key:bool(self.settings.get('portrait_overlay_slots',{}).get(str(i),{}).get(key,key in ('expressions','mesh_dots')))
            for key in ('yolo','mediapipe','mesh_dots','expressions','blob_fill')} for i in range(1,51)}
        self.portrait_blob_opacity={str(i):self.settings.get('portrait_blob_opacity',{}).get(str(i),'Global') for i in range(1,51)}
        self.portrait_window=None
        self.style={
            'face_color':'#41c8ff','person_color':'#2ddc46','object_color':'#fa9132',
            'blob_color':'#1edc96','mesh_color':'#41e0d0','voice_color':'#39e0ce',
            'face_thickness':2,'person_thickness':2,'object_thickness':2,'blob_opacity':27,
        }
        self.style.update({k:v for k,v in self.settings.get('overlay_style',{}).items() if k in self.style})
        self.style_vars={k:(tk.StringVar(value=str(v))) for k,v in self.style.items()}
        for key,var in self.style_vars.items():
            var.trace_add('write',lambda *_args,k=key,v=var:self._style_changed(k,v.get()))
        self.portrait_fps=tk.StringVar(value=str(self.settings.get('portrait_fps','10')))
        self.portrait_mode=tk.StringVar(value=str(self.settings.get('portrait_mode','head')))
        self.portrait_prewarm=tk.StringVar(value=str(self.settings.get('portrait_prewarm','5')))
        self.assign_preview=tk.StringVar(value='Auto Assign: disabled')
        self.voice_preview=[tk.StringVar(value=f'Voice {i}: gotowy') for i in range(1,VOICE_COUNT+1)]
        self.voice_window=None
        old_saved=self.settings.get('tts_voices')
        self.voice_vars=[]
        for i in range(1,VOICE_COUNT+1):
            config=default_voice(i)
            if isinstance(old_saved,list) and len(old_saved)>=i and isinstance(old_saved[i-1],dict):
                config.update(old_saved[i-1])
            elif i==1:
                old_map={'voice':'tts_voice','rate':'tts_rate','volume':'tts_volume',
                         'interval':'tts_interval','threshold':'tts_threshold'}
                for field,legacy in old_map.items():
                    if legacy in self.settings:config[field]=self.settings[legacy]
                for field,legacy in {'local_audio':'tts_local_audio','send_text':'tts_send_text',
                                     'on_change':'tts_only_changes','count':'tts_count',
                                     'expressions':'tts_expressions','objects':'tts_objects',
                                     'contact':'tts_contact'}.items():
                    if legacy in self.settings.get('flags',{}):
                        config[field]=self.settings['flags'][legacy]
            booleans={'enabled','send_to_td','send_audio','send_text','local_audio',
                      'on_change','count','expressions','objects','contact'}
            self.voice_vars.append({key:(tk.BooleanVar(value=bool(value)) if key in booleans
                                 else tk.StringVar(value=str(value))) for key,value in config.items()})
        self.face_details=tk.StringVar(value='Expression readings will appear here once the camera starts.')
        self.yolo_model=tk.StringVar(value=str(self.settings.get('yolo_model','yolo11n.pt')))
        self.yolo_imgsz=tk.StringVar(value=str(self.settings.get('yolo_imgsz','960')))
        self.analysis_width=tk.StringVar(value=str(self.settings.get('analysis_width','1280')))
        selected=self.settings.get('object_classes',list(range(1,80)))
        self.object_classes={i:(i in selected) for i in range(1,len(COCO_CLASSES))}
        self.status=tk.StringVar(value='Ready. Run INSTALL.bat and START.bat. YOLO runs in an isolated environment.')
        self.rtsp_port=tk.StringVar(value=str(self.settings.get('rtsp_port','8554')))
        self.rtsp_streams=tk.StringVar(value=str(self.settings.get('rtsp_streams','5')))
        self.audio_device=tk.StringVar(value=str(self.settings.get('tts_output_device',DEFAULT_DEVICE)))
        self.summary=tk.StringVar(value='FACES 0  |  PEOPLE 0  |  OBJECTS 0  |  CONTACT? 0')
        self.flags={}
        for k,default in {
            'enable_faces':True,'enable_people':True,'enable_objects':True,
            'enable_contact':False,'enable_age':False,
            'blob':True,'outline':True,'mesh':False,'face_boxes':True,
            'face_labels':True,'person_labels':True,'object_labels':True,'voice_labels':True,
            'person_boxes':True,'object_boxes':True,'pose':False,'hud':True,
            'tts_enabled':False,'auto_assign_voices':False,'rtsp_enabled':True,
            'video_rtsp_enabled':False,'portraits_rtsp_enabled':False,
        }.items():
            self.flags[k]=tk.BooleanVar(value=self.settings.get('flags',{}).get(k,default))
            if k in {'blob','outline','mesh','face_boxes','face_labels','person_boxes','person_labels','object_boxes','object_labels','voice_labels','pose','hud'}:
                self.overlay[k]=self.flags[k].get()
        self.find_key=tk.StringVar()
        self.group=tk.StringVar(value='All')
        self.build()
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.refresh_ui()

    def read_settings(self):
        try:return json.loads(CONF.read_text(encoding='utf-8')) if CONF.exists() else {}
        except (OSError,ValueError):return {}

    def write_settings(self):
        try:
            data={'host':self.host.get(),'port':self.port.get(),'max_faces':self.max_faces.get(),
                  'confidence':self.confidence.get(),'yolo_interval':self.period.get(),
                  'yolo_model':self.yolo_model.get(),'yolo_imgsz':self.yolo_imgsz.get(),
                  'analysis_width':self.analysis_width.get(),
                  'tts_voices':self.voice_options(),
                  'tts_http_port':self.tts_http_port.get(),
                  'tts_text_port':self.tts_text_port.get(),
                  'fast_reactions':self.fast_reactions.get(),
                  'reaction_cooldown':self.reaction_cooldown.get(),
                  'rtsp_port':self.rtsp_port.get(),
                  'rtsp_streams':self.rtsp_streams.get(),
                  'video_rtsp_port':self.video_port.get(),
                  'video_rtsp_width':self.video_width.get(),
                  'video_rtsp_fps':self.video_fps.get(),
                  'portrait_limit':self.portrait_limit.get(),
                  'portrait_size':self.portrait_size.get(),
                  'portrait_width':self.portrait_width.get(),
                  'portrait_height':self.portrait_height.get(),
                  'portrait_overlay_slots':self.portrait_overlay_slots,
                  'portrait_blob_opacity':self.portrait_blob_opacity,
                  'overlay_style':self.style,
                  'portrait_fps':self.portrait_fps.get(),
                  'portrait_mode':self.portrait_mode.get(),
                  'portrait_prewarm':self.portrait_prewarm.get(),
                'audio_device':self.audio_device.get(),
                  'tts_output_device':self.audio_device.get(),
                  'object_classes':[i for i,on in self.object_classes.items() if on],
                  'flags':{k:v.get() for k,v in self.flags.items()},
                  'send':{key:on for group,key,default in self.send_catalog
                          if (on:=self.send_enabled[key])!=default}}
            CONF.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
        except OSError as e:self.status.set(f'Unable to save settings: {e}')

    @staticmethod
    def heading(parent,text):
        tk.Label(parent,text=text,fg=C_ACCENT,bg=C_PANEL,anchor='w',
                 justify='left',wraplength=365,
                 font=('Segoe UI Semibold',10)).pack(fill='x',anchor='w',pady=(15,6))

    def txt(self,parent,text,muted=True):
        label=tk.Label(parent,text=text,fg=C_MUTED if muted else C_TEXT,bg=C_PANEL,
                       font=('Segoe UI',9),justify='left',anchor='w',wraplength=365)
        label.pack(fill='x',anchor='w',pady=(2,4))
        return label

    def status_label(self,parent,variable):
        label=tk.Label(parent,textvariable=variable,fg=C_WARN,bg=C_PANEL,
                       justify='left',anchor='w',wraplength=365,
                       font=('Segoe UI',9))
        label.pack(fill='x',anchor='w',pady=(4,7))
        return label

    def entry(self,parent,var):
        w=tk.Entry(parent,textvariable=var,fg=C_TEXT,bg=C_ENTRY,insertbackground=C_TEXT,
                   font=('Consolas',10),relief='flat',bd=0,justify='left')
        w.pack(fill='x',ipady=7,pady=(2,7));return w

    def chk(self,parent,label,key,callback=None):
        # Always show the entire caption; old 310px sidebar clipped portrait toggles.
        w=tk.Checkbutton(parent,text=label,variable=self.flags[key],fg=C_TEXT,bg=C_PANEL,
                         selectcolor=C_ENTRY,activeforeground=C_ACCENT,
                         activebackground=C_PANEL,anchor='w',justify='left',
                         wraplength=345,font=('Segoe UI',9),
                         command=callback or self.on_flag)
        w.pack(fill='x',anchor='w',pady=(3,5))
        return w

    @staticmethod
    def scroll_area(parent,bg):
        host=tk.Frame(parent,bg=bg);host.pack(fill='both',expand=True)
        c=tk.Canvas(host,bg=bg,borderwidth=0,highlightthickness=0)
        scrollbar=ttk.Scrollbar(host,orient='vertical',command=c.yview)
        c.configure(yscrollcommand=scrollbar.set);scrollbar.pack(side='right',fill='y');c.pack(side='left',fill='both',expand=True)
        inner=tk.Frame(c,bg=bg);window=c.create_window((0,0),window=inner,anchor='nw')
        inner.bind('<Configure>',lambda e:c.configure(scrollregion=c.bbox('all')))
        c.bind('<Configure>',lambda e:c.itemconfigure(window,width=e.width))
        return inner,c

    def _style_changed(self,key,value):
        self.style[key]=value
        # The portrait compositor runs in a different thread, so publish a
        # complete copy instead of leaving stale color and thickness settings.
        if hasattr(self,'video_stream') and self.video_stream.active:
            self.video_stream.overlay_style=dict(self.style)

    def color_picker(self, key):
        result=colorchooser.askcolor(color=self.style_vars[key].get(),
                                    title=f'Choose {key.replace("_", " ")}')
        if result and result[1]:self.style_vars[key].set(result[1]);self.write_settings()

    def build_overlay_styles(self, parent):
        self.heading(parent,'OVERLAY COLORS AND LINE WIDTHS')
        self.txt(parent,'Each box type has its own color and line thickness. Changes apply live.')
        for title,color,thick in (
            ('Face / MediaPipe','face_color','face_thickness'),
            ('Person / YOLO','person_color','person_thickness'),
            ('Object / YOLO','object_color','object_thickness')):
            row=tk.Frame(parent,bg=C_PANEL)
            row.pack(fill='x',anchor='w',pady=4)
            tk.Label(row,text=title,fg=C_TEXT,bg=C_PANEL,anchor='w',width=17).pack(side='left')
            tk.Button(row,text='Color',bg=C_ENTRY,fg=C_ACCENT,
                command=lambda k=color:self.color_picker(k),relief='flat',padx=6).pack(side='left',padx=2)
            preview=tk.Label(row,textvariable=self.style_vars[color],fg=C_TEXT,bg=C_PANEL,width=9)
            preview.pack(side='left')
            spin=tk.Spinbox(row,from_=1,to=12,width=3,textvariable=self.style_vars[thick],
                bg=C_ENTRY,fg=C_TEXT,buttonbackground=C_ENTRY,relief='flat')
            spin.pack(side='left',padx=3)
        for title,color in [('Blob fill','blob_color'),('Face mesh','mesh_color'),('Voice tag','voice_color')]:
            row=tk.Frame(parent,bg=C_PANEL);row.pack(fill='x',anchor='w',pady=4)
            tk.Label(row,text=title,fg=C_TEXT,bg=C_PANEL,width=17,anchor='w').pack(side='left')
            tk.Button(row,text='Color',bg=C_ENTRY,fg=C_ACCENT,
                command=lambda k=color:self.color_picker(k),relief='flat').pack(side='left',padx=2)
            tk.Label(row,textvariable=self.style_vars[color],fg=C_TEXT,bg=C_PANEL).pack(side='left')

        row=tk.Frame(parent,bg=C_PANEL)
        row.pack(fill='x',anchor='w',pady=(7,4))
        tk.Label(row,text='Blob fill opacity',fg=C_TEXT,bg=C_PANEL,anchor='w').pack(side='left')
        tk.Label(row,textvariable=self.style_vars['blob_opacity'],fg=C_ACCENT,
                 bg=C_PANEL,width=4,anchor='e').pack(side='right')
        slider=tk.Scale(parent,from_=0,to=100,orient='horizontal',resolution=1,
                        variable=self.style_vars['blob_opacity'],
                        fg=C_TEXT,bg=C_PANEL,troughcolor=C_ENTRY,
                        activebackground=C_ACCENT,highlightthickness=0,
                        showvalue=False,bd=0,relief='flat')
        slider.pack(fill='x',anchor='w',pady=(0,7))
        self.txt(parent,'0% = transparent; 100% = fully opaque face mask. '
                        'Also used by portrait slots without an opacity override.')

    def open_portrait_overlays(self):
        """Independent overlay switches for each /personN, not just one global toggle."""
        if self.portrait_window is not None and self.portrait_window.winfo_exists():
            self.portrait_window.lift();return
        win=tk.Toplevel(self.root);self.portrait_window=win
        win.title('Portrait overlay routing — 50 streams | by Salafurka')
        win.geometry('940x750');win.configure(bg=C_BG)
        tk.Label(win,text='PORTRAIT OVERLAYS — 50 INDIVIDUAL STREAMS',bg=C_BG,fg=C_ACCENT,
                 font=('Segoe UI Semibold',14)).pack(anchor='w',padx=15,pady=(13,6))
        tk.Label(win,text='Enable YOLO, face outlines, mesh dots, expression labels and Blob Fill independently for every /personN. Global opacity follows the CAMERA slider.',
                 bg=C_BG,fg=C_MUTED,justify='left',wraplength=730).pack(anchor='w',padx=15,pady=(0,10))
        defaults=tk.Frame(win,bg=C_PANEL,padx=8,pady=8);defaults.pack(fill='x',padx=14)
        glob={k:tk.BooleanVar(value=k in ('mesh_dots','expressions')) for k in ('yolo','mediapipe','mesh_dots','expressions','blob_fill')}
        tk.Label(defaults,text='APPLY SAME SETTINGS TO ALL 50:',fg=C_ACCENT,bg=C_PANEL).pack(anchor='w')
        line=tk.Frame(defaults,bg=C_PANEL);line.pack(fill='x')
        for key,label in [('yolo','YOLO boxes'),('mediapipe','Face outline'),('mesh_dots','Mesh dots'),('expressions','Expression text'),('blob_fill','Blob Fill')]:
            tk.Checkbutton(line,text=label,variable=glob[key],bg=C_PANEL,fg=C_TEXT,
                selectcolor=C_ENTRY,activebackground=C_PANEL,activeforeground=C_ACCENT).pack(side='left',padx=4)
        body,canvas=self.scroll_area(win,C_PANEL)
        self.settings_canvases.append(canvas)  # Mouse wheel works in 50-slot matrix
        body.configure(padx=12,pady=8)
        header=tk.Frame(body,bg=C_PANEL);header.pack(fill='x')
        for txt,width in [('Stream',12),('YOLO',9),('Outline',9),('Mesh dots',10),('Labels',9),('Blob Fill',9),('Opacity',10)]:
            tk.Label(header,text=txt,bg=C_PANEL,fg=C_ACCENT,width=width,anchor='w').pack(side='left')
        slot_vars={}
        def changed(slot,k,var):
            self.portrait_overlay_slots[str(slot)][k]=var.get()
            if self.video_stream.active:
                self.video_stream.overlay_slots=self.portrait_overlay_slots
            self.write_settings()
        for n in range(1,51):
            row=tk.Frame(body,bg=C_PANEL);row.pack(fill='x',anchor='w')
            tk.Label(row,text=f'/person{n}',width=12,anchor='w',bg=C_PANEL,fg=C_TEXT).pack(side='left')
            slot_vars[n]={}
            for key in ('yolo','mediapipe','mesh_dots','expressions','blob_fill'):
                var=tk.BooleanVar(value=self.portrait_overlay_slots[str(n)][key]);slot_vars[n][key]=var
                tk.Checkbutton(row,text='',variable=var,bg=C_PANEL,fg=C_TEXT,
                    selectcolor=C_ENTRY,activebackground=C_PANEL,
                    command=lambda n=n,k=key,v=var:changed(n,k,v),width=(10 if key=='mesh_dots' else 9)).pack(side='left')
            opacity=tk.StringVar(value=str(self.portrait_blob_opacity[str(n)]))
            def opacity_changed(slot=n,var=opacity):
                self.portrait_blob_opacity[str(slot)]=var.get()
                if self.video_stream.active:
                    self.video_stream.blob_opacity_slots=dict(self.portrait_blob_opacity)
                self.write_settings()
            ttk.Combobox(row,textvariable=opacity,width=8,state='readonly',
                         values=['Global','0','10','20','30','40','50','60','70','80','90','100']).pack(side='left',padx=3)
            opacity.trace_add('write',lambda *_args,n=n,v=opacity:opacity_changed(n,v))
        def apply_all():
            for n in range(1,51):
                for k in glob:
                    v=glob[k].get();slot_vars[n][k].set(v);self.portrait_overlay_slots[str(n)][k]=v
            self.video_stream.overlay_slots=self.portrait_overlay_slots
            self.write_settings()
        tk.Button(defaults,text='Apply to all portrait streams',command=apply_all,
                  bg=C_ACCENT,fg=C_BG,relief='flat',anchor='w',padx=10,pady=6).pack(fill='x',pady=6)
        tk.Button(win,text='Save and close',command=lambda:(self.write_settings(),win.destroy()),
                  bg=C_ENTRY,fg=C_TEXT,relief='flat',pady=8).pack(fill='x',padx=14,pady=10)

    def build(self):
        header=tk.Frame(self.root,bg=C_BG);header.pack(fill='x',padx=16,pady=(8,4))
        if ICON.exists():
            try:
                icon=Image.open(ICON).convert('RGBA').resize((34,34),Image.Resampling.LANCZOS)
                self.icon_photo=ImageTk.PhotoImage(icon)
                tk.Label(header,image=self.icon_photo,bg=C_BG).pack(side='left',padx=(0,8))
            except Exception:pass
        tk.Label(header,text='FACETRACK STUDIO',bg=C_BG,fg=C_ACCENT,
                 font=('Segoe UI Semibold',20)).pack(side='left')
        tk.Label(header,text='v9.1.2 · by Salafurka',bg=C_BG,fg=C_MUTED,
                 font=('Segoe UI',11)).pack(side='left',padx=12)
        tk.Label(header,text='MediaPipe · YOLO · Pose · 15 TTS · OSC',bg=C_BG,fg=C_MUTED,
                 font=('Segoe UI',10)).pack(side='right')
        body=tk.Frame(self.root,bg=C_BG);body.pack(fill='both',expand=True,padx=12,pady=8)
        # Fixed wider sidebar with compact navigation: all settings align left and wrap.
        left=tk.Frame(body,bg=C_PANEL,width=425)
        left.pack(side='left',fill='y');left.pack_propagate(False)
        tk.Label(left,text='SETTINGS',fg=C_ACCENT,bg=C_PANEL,
                 anchor='w',font=('Segoe UI Semibold',12)).pack(fill='x',padx=14,pady=(11,7))
        style=ttk.Style(self.root)
        try:
            if 'clam' in style.theme_names():style.theme_use('clam')
        except tk.TclError:pass
        style.configure('FT.TNotebook',background=C_PANEL,borderwidth=0)
        style.configure('FT.TNotebook.Tab',font=('Segoe UI Semibold',9),
                        padding=(10,8),background=C_ENTRY,foreground=C_TEXT)
        style.map('FT.TNotebook.Tab',
                  background=[('selected',C_ACCENT)],
                  foreground=[('selected',C_BG)])
        self.settings_notebook=ttk.Notebook(left,style='FT.TNotebook')
        self.settings_notebook.pack(fill='both',expand=True,padx=(7,6),pady=(0,3))
        self.settings_tabs={}
        self.settings_canvases=[]
        def page(name):
            wrapper=tk.Frame(self.settings_notebook,bg=C_PANEL)
            self.settings_notebook.add(wrapper,text=name)
            inner,canvas=self.scroll_area(wrapper,C_PANEL)
            inner.configure(padx=14,pady=11)
            self.settings_tabs[name]=inner
            self.settings_canvases.append(canvas)
            return inner

        camera=page('CAMERA')
        self.heading(camera,'CAMERA SOURCE')
        self.txt(camera,'USB index 0 / 1 / 2, or a camera RTSP URL.')
        self.entry(camera,self.source)
        self.txt(camera,'Example: rtsp://USER:PASSWORD@CAMERA_IP:554/stream1')
        self.heading(camera,'VIDEO OVERLAYS')
        for label,key in [('Face blob fill','blob'),
                          ('Face outline','outline'),('Face Mesh dots','mesh'),
                          ('Face bounding boxes','face_boxes'),('Expression labels (kiss / smile / etc.)','face_labels'),
                          ('Person bounding boxes','person_boxes'),('Person ID labels','person_labels'),
                          ('Object bounding boxes','object_boxes'),('Object name labels','object_labels'),
                          ('Voice / person labels','voice_labels'),
                          ('Pose keypoints','pose'),('Counter HUD','hud')]:
            self.chk(camera,label,key)
        self.build_overlay_styles(camera)
        self.heading(camera,'PREVIEW')
        self.txt(camera,'The annotated camera preview appears in the center. '
                        'Text updates will never move the video.')

        ai=page('ANALYSIS')
        self.heading(ai,'ANALYSIS ENGINES')
        self.chk(ai,'MediaPipe — faces and expressions','enable_faces')
        self.chk(ai,'YOLO — people count','enable_people')
        self.chk(ai,'YOLO — COCO-80 objects (phone, chair, couch...)','enable_objects')
        tk.Button(ai,text='CHOOSE OBJECT CLASSES (80)',command=self.open_object_classes,
                  bg=C_ENTRY,fg=C_ACCENT,relief='flat',anchor='w',padx=11,pady=9).pack(fill='x',pady=(3,6))
        self.chk(ai,'YOLO Pose — possible contact (2D)','enable_contact')
        self.chk(ai,'Estimated age range (optional)','enable_age')
        self.txt(ai,'Contact detection is only an estimate from a 2D image.')
        self.heading(ai,'ACCURACY / PERFORMANCE')
        self.txt(ai,'Maximum face detections (1–50)');self.entry(ai,self.max_faces)
        self.txt(ai,'YOLO model: n = faster, s = more accurate, m = heavier')
        ttk.Combobox(ai,textvariable=self.yolo_model,
                     values=['yolo11n.pt','yolo11s.pt','yolo11m.pt'],
                     state='readonly').pack(fill='x',pady=(2,7))
        self.txt(ai,'YOLO inference size (higher helps with small objects)')
        ttk.Combobox(ai,textvariable=self.yolo_imgsz,values=['640','960','1280'],
                     state='readonly').pack(fill='x',pady=(2,7))
        self.txt(ai,'Maximum analysis image width')
        ttk.Combobox(ai,textvariable=self.analysis_width,values=['960','1280','1920'],
                     state='readonly').pack(fill='x',pady=(2,7))
        self.txt(ai,'YOLO confidence threshold (0.05–0.9)');self.entry(ai,self.confidence)
        self.txt(ai,'YOLO detection interval [seconds]');self.entry(ai,self.period)
        self.txt(ai,'Running 50 faces and YOLO can be GPU intensive. '
                    'MediaPipe cannot guarantee 50 simultaneous face detections.')

        video=page('VIDEO')
        self.heading(video,'MAIN VIDEO — RTSP TO TD')
        self.chk(video,'STREAM MAIN VIDEO WITH OVERLAYS',
                 'video_rtsp_enabled',self.video_toggle)
        self.heading(video,'PORTRAITS — 50 INDIVIDUAL STREAMS')
        self.portraits_toggle_widget=self.chk(
            video,'STREAM INDIVIDUAL PORTRAITS /person1 ... /person50',
            'portraits_rtsp_enabled',self.video_toggle)
        self.txt(video,'Enable to receive /person1, /person2, etc. '
                       'in separate Video Stream In TOP operators.',muted=False)
        self.txt(video,'Both feeds can run concurrently. '
                       'After changing portrait size or FPS, use STOP → START.')
        self.status_label(video,self.video_status)
        self.heading(video,'STREAM QUALITY / PORT')
        self.txt(video,'VIDEO RTSP port (default 8555)');self.entry(video,self.video_port)
        self.txt(video,'Main video width')
        ttk.Combobox(video,textvariable=self.video_width,values=['640','960','1280','1920'],
                     state='readonly').pack(fill='x',pady=(2,7))
        self.txt(video,'Main video FPS')
        ttk.Combobox(video,textvariable=self.video_fps,values=['10','15','20','25','30'],
                     state='readonly').pack(fill='x',pady=(2,7))
        self.heading(video,'PORTRAIT CROPPING')
        self.txt(video,'Portrait crop framing: face / head / body')
        ttk.Combobox(video,textvariable=self.portrait_mode,
                     values=['face','head','body'],state='readonly').pack(fill='x',pady=(2,7))
        self.txt(video,'Max portrait slots (1–50)');self.entry(video,self.portrait_limit)
        self.txt(video,'Portrait WIDTH (px, even; try 360 for vertical)')
        self.entry(video,self.portrait_width)
        self.txt(video,'Portrait HEIGHT (px, even; try 640 for vertical)')
        self.entry(video,self.portrait_height)
        self.txt(video,'Examples: 256 × 256 square  |  360 × 640 vertical  |  640 × 360 horizontal')
        self.heading(video,'INDIVIDUAL OVERLAYS PER PORTRAIT')
        self.txt(video,'Each /personN has independent YOLO, face outline, Face Mesh dots, expression captions and Blob Fill; opacity can be Global or 0–100%.')
        tk.Button(video,text='Configure overlays for /person1–/person50',
                  command=self.open_portrait_overlays,bg=C_ENTRY,fg=C_ACCENT,
                  relief='flat',anchor='w',padx=12,pady=10).pack(fill='x',pady=(4,8))
        self.txt(video,'Number of prestarted streams (e.g. 5)')
        self.entry(video,self.portrait_prewarm)
        self.txt(video,'Portrait FPS')
        ttk.Combobox(video,textvariable=self.portrait_fps,
                     values=['5','10','15'],state='readonly').pack(fill='x',pady=(2,7))
        self.heading(video,'TOUCHDESIGNER ADDRESSES')
        self.txt(video,'Main feed: rtsp://127.0.0.1:8555/facetrack',muted=False)
        self.txt(video,'Portrait grid: rtsp://127.0.0.1:8555/portraits',muted=False)
        self.txt(video,'Portrait 1: rtsp://127.0.0.1:8555/person1',muted=False)
        self.txt(video,'Portraits 2–50: change /personN number.')
        self.txt(video,'If RTSP fails, run DIAGNOZA_PORTOW.bat and TEST_VIDEO_RTSP.bat. '
                       'Monitor CPU/GPU load when using many video channels.')

        audio=page('AUDIO')
        self.heading(audio,'TTS — FIFTEEN INDEPENDENT VOICES')
        self.chk(audio,'ENABLE SPEECH SYNTHESIS (MASTER)','tts_enabled',self.speech_toggle)
        self.chk(audio,'STREAM RTSP AUDIO (up to 15 CHANNELS)',
                 'rtsp_enabled',self.speech_toggle)
        self.heading(audio,'AUTOMATIC VOICE ASSIGNMENT')
        self.chk(audio,'AUTO ASSIGN — one voice per person (up to 15)',
                 'auto_assign_voices',self.auto_mode_toggle)
        self.txt(audio,'Each person is assigned the next free voice. '
                       'The assignment persists briefly after detection loss.')
        self.status_label(audio,self.assign_preview)
        tk.Button(audio,text='CONFIGURE VOICES 1–15',command=self.open_voice_panel,
                  bg=C_ENTRY,fg=C_ACCENT,relief='flat',anchor='w',padx=12,pady=10,
                  font=('Segoe UI Semibold',10)).pack(fill='x',pady=(5,11))
        self.heading(audio,'FAST REACTIONS / LIVE TEXT')
        tk.Checkbutton(audio,text='React immediately to people, expressions, contact and new objects',
                       variable=self.fast_reactions,bg=C_PANEL,fg=C_TEXT,selectcolor=C_ENTRY,
                       activebackground=C_PANEL,activeforeground=C_ACCENT,
                       anchor='w',justify='left',wraplength=360,
                       command=self.speech_toggle).pack(fill='x',anchor='w',pady=4)
        self.txt(audio,'Minimum time between urgent reactions (seconds)')
        ttk.Combobox(audio,textvariable=self.reaction_cooldown,
                     values=['0.3','0.5','0.65','1','1.5','2','3'],state='readonly').pack(fill='x',pady=(1,8))
        self.txt(audio,'OSC In DAT: current spoken text on UDP 9001. Text clears when voice stops.')
        self.heading(audio,'RTSP / PLAYBACK')
        self.txt(audio,'AUDIO RTSP port (default 8554)');self.entry(audio,self.rtsp_port)
        self.txt(audio,'RTSP voice streams to encode (1–15, default 5)')
        ttk.Combobox(audio,textvariable=self.rtsp_streams,values=[str(i) for i in range(1,16)],state='readonly').pack(fill='x',pady=(2,7))
        self.txt(audio,'Windows audio output device')
        ttk.Combobox(audio,textvariable=self.audio_device,
                     values=available_audio_devices(),state='readonly').pack(fill='x',pady=(2,7))
        tk.Button(audio,text='Apply audio device',command=self.speech_toggle,
                  bg=C_ENTRY,fg=C_TEXT,relief='flat',anchor='w',padx=11,pady=8).pack(fill='x',pady=(3,5))
        self.status_label(audio,self.rtsp_status)
        self.txt(audio,'Voice 1: rtsp://127.0.0.1:8554/voice1',muted=False)
        self.txt(audio,'Voices 2–15: change /voiceN number. Increase RTSP stream count to send voices 6–15.')
        self.heading(audio,'OPTIONAL WAV / OSC TEXT')
        self.txt(audio,'HTTP WAV port');self.entry(audio,self.tts_http_port)
        self.txt(audio,'OSC text port');self.entry(audio,self.tts_text_port)
        tk.Button(audio,text='Apply TTS / OSC',command=self.speech_toggle,
                  bg=C_ENTRY,fg=C_TEXT,relief='flat',anchor='w',padx=11,pady=8).pack(fill='x',pady=(4,8))
        self.txt(audio,'WAV files are an alternative to live RTSP streams. '
                       'Each voice has independent speaking rate and pitch.')

        osc=page('OSC')
        self.heading(osc,'PARAMETERS AND TRIGGERS → TOUCHDESIGNER')
        self.txt(osc,'TouchDesigner destination IP')
        self.entry(osc,self.host)
        self.txt(osc,'Use 127.0.0.1 when both apps run on the same PC.')
        self.txt(osc,'OSC In CHOP port (default 9000)');self.entry(osc,self.port)
        self.txt(osc,'Choose the outgoing OSC channels with checkboxes '
                     'in the panel on the right.')
        self.heading(osc,'OUTPUT QUICK REFERENCE')
        self.txt(osc,'OSC counts and triggers: UDP 9000')
        self.txt(osc,'OSC speech text: UDP 9001 (OSC In DAT; one current subtitle per voice)')
        self.txt(osc,'Audio RTSP: TCP 8554, /voice1 … /voice15 (number of encoders set in AUDIO)')
        self.txt(osc,'Video RTSP: TCP 8555, /facetrack /portraits /person1…50')
        self.txt(osc,'WAV HTTP: TCP 8765')
        self.txt(osc,'Changing analysis or portrait encoding settings may require STOP → START.')

        # START / STOP remain visible regardless of selected settings category.
        controls=tk.Frame(left,bg=C_PANEL,padx=12,pady=9)
        controls.pack(fill='x',side='bottom')
        buttons=tk.Frame(controls,bg=C_PANEL);buttons.pack(fill='x',pady=(0,7))
        tk.Button(buttons,text='▶ START',command=self.start,bg=C_ACCENT,fg=C_BG,
                  font=('Segoe UI Semibold',11),relief='flat',pady=10).pack(side='left',fill='x',expand=True,padx=(0,5))
        tk.Button(buttons,text='■ STOP',command=self.stop,bg=C_ENTRY,fg=C_TEXT,
                  font=('Segoe UI Semibold',11),relief='flat',pady=10).pack(side='left',fill='x',expand=True)
        tk.Button(controls,text='SAVE SETTINGS',command=self.write_settings,
                  bg=C_ENTRY,fg=C_TEXT,relief='flat',anchor='w',padx=12,pady=7).pack(fill='x')
        self.settings_notebook.select(3)  # VIDEO with portrait toggle visible on launch.
        self.root.bind_all('<MouseWheel>',self.on_mousewheel,add='+')
        self.root.bind_all('<Button-4>',self.on_mousewheel,add='+')
        self.root.bind_all('<Button-5>',self.on_mousewheel,add='+')

        right=tk.Frame(body,bg=C_PANEL,width=350);right.pack(side='right',fill='y');right.pack_propagate(False)
        tk.Label(right,text='OSC / CHOP CHANNELS',fg=C_ACCENT,bg=C_PANEL,
                 font=('Segoe UI Semibold',12)).pack(anchor='w',padx=10,pady=(12,5))
        tk.Label(right,text='Each checkbox controls one OSC address.',fg=C_MUTED,bg=C_PANEL,
                 font=('Segoe UI',9)).pack(anchor='w',padx=10)
        optrow=tk.Frame(right,bg=C_PANEL);optrow.pack(fill='x',padx=10,pady=(8,4))
        tk.Button(optrow,text='Select visible',command=lambda:self.toggle_visible(True),bg=C_ENTRY,fg=C_TEXT,relief='flat').pack(side='left',padx=(0,5))
        tk.Button(optrow,text='Deselect visible',command=lambda:self.toggle_visible(False),bg=C_ENTRY,fg=C_TEXT,relief='flat').pack(side='left')
        finder=tk.Entry(right,textvariable=self.find_key,bg=C_ENTRY,fg=C_TEXT,insertbackground=C_TEXT,relief='flat')
        finder.pack(fill='x',padx=10,ipady=7,pady=(6,4))
        self.find_key.trace_add('write',lambda *_:self.reset_channel_page())
        groups=['All']+list(dict.fromkeys(g for g,_,_ in self.send_catalog))
        style=ttk.Style();style.configure('FT.TCombobox',fieldbackground=C_ENTRY)
        select=ttk.Combobox(right,textvariable=self.group,values=groups,state='readonly',style='FT.TCombobox')
        select.pack(fill='x',padx=10,pady=4);select.bind('<<ComboboxSelected>>',lambda e:self.reset_channel_page())
        page_row=tk.Frame(right,bg=C_PANEL);page_row.pack(fill='x',padx=10,pady=2)
        tk.Button(page_row,text='More channels ▼',command=self.more_channels,
                  bg=C_ENTRY,fg=C_TEXT,relief='flat').pack(fill='x')
        self.page_limit=120
        self.selection_caption=tk.Label(right,text='',fg=C_MUTED,bg=C_PANEL,font=('Segoe UI',9))
        self.selection_caption.pack(anchor='w',padx=10,pady=3)
        self.send_list,self.send_canvas=self.scroll_area(right,C_PANEL)
        self.build_send_list()

        center=tk.Frame(body,bg=C_BG)
        center.pack(side='left',fill='both',expand=True,padx=12)
        # Fixed-height telemetry area prevents camera preview shifting as text wraps.
        info=tk.Frame(center,bg=C_BG,height=141)
        info.pack(fill='x',side='top')
        info.pack_propagate(False)
        tk.Label(info,textvariable=self.summary,fg=C_ACCENT,bg=C_BG,
                 height=1,anchor='w',font=('Consolas',13)).pack(fill='x',pady=(3,4))
        tk.Label(info,text='EXPRESSION READINGS (strongest face patterns)',
                 fg=C_ACCENT,bg=C_BG,font=('Segoe UI Semibold',10),
                 height=1,anchor='w').pack(fill='x',pady=(2,1))
        tk.Label(info,textvariable=self.face_details,fg=C_TEXT,bg=C_BG,
                 height=2,justify='left',anchor='nw',wraplength=750,
                 font=('Consolas',9)).pack(fill='x')
        tk.Label(info,textvariable=self.speech_preview,fg=C_WARN,bg=C_BG,
                 height=2,justify='left',anchor='nw',wraplength=750,
                 font=('Segoe UI',10)).pack(fill='x',pady=(3,0))
        camera=tk.Frame(center,bg='#090C10')
        camera.pack(side='top',fill='both',expand=True)
        self.preview=tk.Label(camera,bg='#090C10',fg=C_MUTED,
                              text='CAMERA PREVIEW\nUSB / RTSP',font=('Segoe UI',15))
        self.preview.pack(fill='both',expand=True)
        footer=tk.Frame(center,bg=C_BG,height=47)
        footer.pack(side='bottom',fill='x')
        footer.pack_propagate(False)
        tk.Label(footer,textvariable=self.status,fg=C_MUTED,bg=C_BG,
                 justify='left',anchor='w',height=1,wraplength=750,
                 font=('Segoe UI',9)).pack(fill='x',pady=(6,0))
        tk.Label(footer,text='OSC: /face_count, /people_count, /voice1_smile ... /voice15_smile',
                 fg=C_MUTED,bg=C_BG,font=('Consolas',8),anchor='w',height=1).pack(fill='x')

    def on_mousewheel(self,event):
        """Scroll whichever settings/OSC list is under the pointer, on Windows or Linux."""
        widget=event.widget
        canvas_set=set(self.settings_canvases)
        if hasattr(self,'send_canvas'):canvas_set.add(self.send_canvas)
        while widget is not None:
            if widget in canvas_set:
                if getattr(event,'num',None)==4:direction=-1
                elif getattr(event,'num',None)==5:direction=1
                else:
                    delta=getattr(event,'delta',0)
                    direction=-1 if delta>0 else (1 if delta<0 else 0)
                if direction:widget.yview_scroll(direction,'units')
                return 'break'
            widget=getattr(widget,'master',None)
        return None

    def reset_channel_page(self):
        self.page_limit=120
        self.build_send_list()

    def more_channels(self):
        self.page_limit+=120
        self.build_send_list()

    def open_object_classes(self):
        """Class selection is separate from what is sent by OSC."""
        if hasattr(self,'class_window') and self.class_window.winfo_exists():
            self.class_window.lift();return
        win=tk.Toplevel(self.root);self.class_window=win
        win.title('YOLO COCO-80 · Object classes — by Salafurka')
        win.geometry('490x620');win.configure(bg=C_BG)
        tk.Label(win,text='YOLO COCO: choose detection classes',bg=C_BG,fg=C_ACCENT,
                 font=('Segoe UI Semibold',13)).pack(anchor='w',padx=14,pady=(10,5))
        tk.Label(win,text='Person detection is controlled separately by the People Count checkbox.\n'
                  'Apply model changes with STOP → START.',bg=C_BG,fg=C_MUTED,
                  justify='left').pack(anchor='w',padx=14)
        search=tk.StringVar()
        tk.Entry(win,textvariable=search,bg=C_ENTRY,fg=C_TEXT,
                 insertbackground=C_TEXT,relief='flat').pack(fill='x',padx=14,pady=10,ipady=7)
        btns=tk.Frame(win,bg=C_BG);btns.pack(fill='x',padx=14,pady=5)
        inner,canvas=self.scroll_area(win,C_BG)
        vars_by_id={i:tk.BooleanVar(value=self.object_classes.get(i,True))
                    for i in range(1,len(COCO_CLASSES))}
        selected_label=tk.Label(win,text='',bg=C_BG,fg=C_ACCENT)
        selected_label.pack(anchor='w',padx=14,pady=3)
        def sync(i,var):
            self.object_classes[i]=var.get()
            selected_label.config(text=f'Selected classes: {sum(self.object_classes.values())} / 79')
        def show(*_):
            for child in inner.winfo_children():child.destroy()
            term=search.get().strip().lower()
            for i in range(1,len(COCO_CLASSES)):
                name=COCO_CLASSES[i];pl=''  # English-only UI labels
                if term and not (term in name.lower() or term in pl.lower() or term==str(i)):
                    continue
                var=vars_by_id[i]
                tk.Checkbutton(inner,text=f'{i:02d}  {name}'+(f'  ·  {pl}' if pl else ''),
                    variable=var,command=lambda i=i,v=var:sync(i,v),
                    fg=C_TEXT,bg=C_BG,selectcolor=C_ENTRY,
                    activeforeground=C_ACCENT,activebackground=C_BG,
                    font=('Segoe UI',10)).pack(anchor='w',padx=13,pady=1)
            selected_label.config(text=f'Selected classes: {sum(self.object_classes.values())} / 79')
            canvas.yview_moveto(0)
        def all_set(on):
            for i,var in vars_by_id.items():
                var.set(on);self.object_classes[i]=on
            show()
        tk.Button(btns,text='Select all',command=lambda:all_set(True),bg=C_ENTRY,fg=C_TEXT,
                  relief='flat').pack(side='left',padx=(0,7))
        tk.Button(btns,text='Deselect all',command=lambda:all_set(False),bg=C_ENTRY,fg=C_TEXT,
                  relief='flat').pack(side='left')
        tk.Button(btns,text='Phone + furniture + dishes',command=lambda:self.quick_object_classes(vars_by_id,show),
                  bg=C_ENTRY,fg=C_ACCENT,relief='flat').pack(side='left',padx=7)
        search.trace_add('write',show)
        show()

    def quick_object_classes(self,vars_by_id,refresh):
        wanted={39,40,41,56,57,60,62,63,67}
        for i,var in vars_by_id.items():
            var.set(i in wanted);self.object_classes[i]=i in wanted
        refresh()

    def list_visible(self):
        query=self.find_key.get().strip().lower();grp=self.group.get()
        return [key for group,key,_ in self.send_catalog
                if (grp=='All' or group==grp) and (not query or query in key.lower())]

    def build_send_list(self):
        if not hasattr(self,'send_list'):return
        for widget in self.send_list.winfo_children():widget.destroy()
        visible=self.list_visible()
        self.selection_caption.configure(text=f'Showing {min(len(visible),self.page_limit)}/{len(visible)} · enabled: {sum(self.send_enabled.values())}/{len(self.send_enabled)}')
        self.send_vars={}
        if not visible:
            tk.Label(self.send_list,text='No results.',fg=C_MUTED,bg=C_PANEL).pack(anchor='w',padx=10,pady=8)
            return
        for key in visible[:self.page_limit]:
            var=tk.BooleanVar(value=self.send_enabled[key]);self.send_vars[key]=var
            tk.Checkbutton(self.send_list,text='/'+key,variable=var,
                           command=lambda k=key,v=var:self.change_send(k,v.get()),
                           selectcolor=C_ENTRY,fg=C_TEXT,bg=C_PANEL,
                           activeforeground=C_ACCENT,activebackground=C_PANEL,
                           font=('Consolas',9),anchor='w',justify='left',
                           wraplength=305).pack(fill='x',anchor='w',padx=8,pady=1)
        self.send_canvas.yview_moveto(0)

    def change_send(self,key,on):
        with self.send_lock:self.send_enabled[key]=bool(on)
        if not on:self.osc.send(key,0)  # clear any stale TD value when disabled
        self.selection_caption.configure(text=f'Showing {min(len(self.list_visible()),self.page_limit)}/{len(self.list_visible())} · enabled: {sum(self.send_enabled.values())}/{len(self.send_enabled)}')

    def toggle_visible(self,on):
        keys=self.list_visible()[:self.page_limit]
        with self.send_lock:
            for k in keys:self.send_enabled[k]=bool(on)
        if not on:
            for k in keys:self.osc.send(k,0)
        self.build_send_list()

    def on_flag(self):
        for k in self.overlay:self.overlay[k]=self.flags[k].get()
        if self.worker and self.worker.thread and self.worker.thread.is_alive():
            self.status.set('Changing AI engines requires STOP → START. Overlays update immediately.')

    def video_toggle(self):
        # Explicitly unchecking both streaming flags stops MediaMTX.
        # The normal camera STOP button deliberately does NOT stop RTSP.
        enabled=(self.flags['video_rtsp_enabled'].get() or
                 self.flags['portraits_rtsp_enabled'].get())
        if not enabled and self.video_stream.active:
            self.video_stream.stop()
            self.video_status.set('VIDEO RTSP: disabled')
        elif self.worker and self.worker.thread and self.worker.thread.is_alive():
            if enabled and not self.video_stream.active:
                self.start_video()
            elif enabled:
                self.video_status.set('Video encoding changes require STOP → START (TD reconnect may be required)')
        self.write_settings()

    def start_video(self):
        if not (self.flags['video_rtsp_enabled'].get() or
                self.flags['portraits_rtsp_enabled'].get()):return
        try:
            self.video_stream.start(port=self.video_port.get(),width=self.video_width.get(),
                                    fps=self.video_fps.get(),
                                    portraits_enabled=self.flags['portraits_rtsp_enabled'].get(),
                                    max_portraits=self.portrait_limit.get(),
                                    portrait_size=self.portrait_size.get(),
                                    portrait_width=self.portrait_width.get(),
                                    portrait_height=self.portrait_height.get(),
                                    overlay_slots=self.portrait_overlay_slots,
                                    blob_opacity_slots=self.portrait_blob_opacity,
                                    overlay_style=self.style,
                                    portrait_fps=self.portrait_fps.get(),
                                    portrait_mode=self.portrait_mode.get(),
                                    prewarm=self.portrait_prewarm.get())
            self.video_status.set('VIDEO RTSP: /facetrack active (stays online after STOP)')
        except (OSError,RuntimeError,ValueError) as exc:
            self.video_status.set('VIDEO ERROR: '+str(exc))
            # Camera and existing OSC/TTS remain usable without optional video.

    def voice_options(self):
        return [{key:var.get() for key,var in voice.items()} for voice in self.voice_vars]

    def speech_options(self):
        return {'auto_assign':self.flags['auto_assign_voices'].get(),
                'rtsp_enabled':self.flags['rtsp_enabled'].get(),
                'rtsp_port':self.rtsp_port.get(),
                'rtsp_streams':int(self.rtsp_streams.get()),
                'audio_device':self.audio_device.get(),
                'http_port':int(self.tts_http_port.get()),
                'text_port':int(self.tts_text_port.get()),
                'fast_reactions':self.fast_reactions.get(),
                'reaction_cooldown':float(self.reaction_cooldown.get()),
                'voices':self.voice_options()}

    def auto_mode_toggle(self):
        if self.flags['auto_assign_voices'].get():
            # Enabling auto mode activates all 15 voice slots; individual slots remain toggleable.
            # Users can still disable any one of them in the voice panel.
            for vars_ in self.voice_vars:
                vars_['enabled'].set(True)
                vars_['expressions'].set(True)
        self.speech_toggle()

    def speech_toggle(self):
        try:
            options=self.speech_options()
            self.speech.configure(options)
            if self.flags['tts_enabled'].get():
                if not self.speech.enabled and not self.speech.turn_on():
                    self.flags['tts_enabled'].set(False)
            else:
                self.speech.turn_off()
            self.speech_preview.set(self.speech.status)
            self.rtsp_status.set(('RTSP LIVE: port '+str(self.speech.rtsp.port) + ' / voice1…voice'+str(self.speech.rtsp.stream_count))
                                 if self.speech.rtsp.active else
                                 ('RTSP: '+self.speech.rtsp_error if self.speech.rtsp_error else 'RTSP disabled'))
            self.write_settings()
        except (ValueError,OSError,RuntimeError) as exc:
            self.speech_preview.set('ERROR: '+str(exc))
            messagebox.showerror('Speech SAPI5 · 15 voices',str(exc))

    def open_voice_panel(self):
        if self.voice_window is not None and self.voice_window.winfo_exists():
            self.voice_window.lift()
            self.voice_window.focus_force()
            return
        win=tk.Toplevel(self.root)
        self.voice_window=win
        win.title('FaceTrack Studio — 15 voices | by Salafurka')
        win.geometry('860x820')
        win.minsize(600,670)
        win.configure(bg=C_BG)
        if ICON.exists():
            try:win.iconbitmap(str(ICON))
            except tk.TclError:pass
        tk.Label(win,text='15 INDEPENDENT VOICES',font=('Segoe UI Semibold',17),
                 bg=C_BG,fg=C_ACCENT).pack(anchor='w',padx=18,pady=(14,4))
        tk.Label(win,text='AUTO assigns up to 15 voices to tracked persons. Each has independent WAV, OSC, speed and pitch.',
                 bg=C_BG,fg=C_MUTED,anchor='w',justify='left',wraplength=650).pack(fill='x',padx=18,pady=(0,10))
        workspace=tk.Frame(win,bg=C_PANEL)
        workspace.pack(fill='both',expand=True,padx=14,pady=5)
        rail=tk.Frame(workspace,bg=C_BG,width=145)
        rail.pack(side='left',fill='y',padx=(0,8))
        tk.Label(rail,text='SELECT VOICE',bg=C_BG,fg=C_ACCENT,
                 anchor='w').pack(fill='x',padx=6,pady=6)
        selector=tk.Listbox(rail,exportselection=False,activestyle='none',
                            selectbackground=C_ACCENT,selectforeground=C_BG,
                            bg=C_ENTRY,fg=C_TEXT,relief='flat',
                            font=('Segoe UI',10),width=17,height=17)
        selector.pack(fill='y',expand=True)
        for i in range(1,VOICE_COUNT+1): selector.insert('end',f'VOICE {i:02d}')
        panes=tk.Frame(workspace,bg=C_PANEL)
        panes.pack(side='left',fill='both',expand=True)
        voice_panels=[]
        installed=[GENDER_FREE_DEFAULT,SYSTEM_DEFAULT]+installed_voices()
        for index,vars_ in enumerate(self.voice_vars,1):
            pane=tk.Frame(panes,bg=C_PANEL,padx=16,pady=12)
            voice_panels.append(pane)
            def check(label,name):
                tk.Checkbutton(pane,text=label,variable=vars_[name],fg=C_TEXT,bg=C_PANEL,
                               selectcolor=C_ENTRY,activeforeground=C_ACCENT,
                               activebackground=C_PANEL,font=('Segoe UI',10),
                               anchor='w',justify='left',wraplength=620,
                               command=self.speech_toggle).pack(fill='x',anchor='w',pady=2)
            def field(label,name):
                tk.Label(pane,text=label,fg=C_MUTED,bg=C_PANEL,
                         font=('Segoe UI',9)).pack(fill='x',anchor='w',pady=(8,2))
                box=tk.Entry(pane,textvariable=vars_[name],bg=C_ENTRY,fg=C_TEXT,
                             insertbackground=C_TEXT,relief='flat',font=('Consolas',10))
                box.pack(fill='x',ipady=4)
                box.bind('<FocusOut>',lambda _e:self.speech_toggle())
                box.bind('<Return>',lambda _e:self.speech_toggle())
            check('Enable VOICE '+str(index),'enabled')
            check('Send voice to TouchDesigner (OSC + HTTP)','send_to_td')
            check('Send WAV over HTTP','send_audio')
            check('Send text to OSC In DAT','send_text')
            check('Play voice locally','local_audio')
            check('Speak only when results change','on_change')
            tk.Label(pane,text='Base voice — installed Windows SAPI5 voices',fg=C_MUTED,
                     bg=C_PANEL,font=('Segoe UI',9)).pack(anchor='w',pady=(10,2))
            ttk.Combobox(pane,textvariable=vars_['voice'],values=installed,
                         state='readonly').pack(fill='x',pady=2)
            row=tk.Frame(pane,bg=C_PANEL);row.pack(fill='x',pady=(4,2))
            for label,name in [('RATE -10…10','rate'),('PITCH -10…10','pitch'),
                               ('VOLUME 0…100','volume')]:
                cell=tk.Frame(row,bg=C_PANEL);cell.pack(side='left',expand=True,fill='x',padx=3)
                tk.Label(cell,text=label,fg=C_MUTED,bg=C_PANEL,font=('Segoe UI',8)).pack(anchor='w')
                w=tk.Spinbox(cell,from_=(-10 if name!='volume' else 0),
                             to=(10 if name!='volume' else 100),textvariable=vars_[name],
                             increment=1,bg=C_ENTRY,fg=C_TEXT,buttonbackground=C_ENTRY,
                             relief='flat',width=7)
                w.pack(fill='x',ipady=3)
                w.bind('<Return>',lambda _e:self.speech_toggle())
                w.bind('<FocusOut>',lambda _e:self.speech_toggle())
            field('Periodic narration interval (seconds; urgent reactions bypass this)','interval')
            field('Expression threshold (0.1–0.9)','threshold')
            tk.Label(pane,text='WHAT THIS VOICE READS',fg=C_ACCENT,bg=C_PANEL,
                     font=('Segoe UI Semibold',9)).pack(anchor='w',pady=(9,3))
            topics=tk.Frame(pane,bg=C_PANEL);topics.pack(fill='x')
            for label,key in [('People count','count'),('Facial expressions','expressions'),
                              ('YOLO objects','objects'),('Interactions','contact')]:
                tk.Checkbutton(topics,text=label,variable=vars_[key],fg=C_TEXT,bg=C_PANEL,
                               selectcolor=C_ENTRY,activebackground=C_PANEL,
                               activeforeground=C_ACCENT,command=self.speech_toggle).pack(side='left',padx=(0,9))
            tools=tk.Frame(pane,bg=C_PANEL);tools.pack(fill='x',pady=(12,5))
            tk.Button(tools,text='▶ TEST VOICE '+str(index),
                      command=lambda i=index:self.test_tts_voice(i),
                      bg=C_ENTRY,fg=C_ACCENT,relief='flat',pady=6).pack(side='left',fill='x',expand=True)
            tk.Button(tools,text='APPLY',command=self.speech_toggle,
                      bg=C_ACCENT,fg=C_BG,relief='flat',pady=6).pack(side='left',fill='x',expand=True,padx=(8,0))
            tk.Label(pane,textvariable=self.voice_preview[index-1],fg=C_WARN,bg=C_PANEL,
                     wraplength=640,justify='left').pack(fill='x',anchor='w',pady=6)
        def select_voice(_event=None):
            indexes=selector.curselection()
            if not indexes:return
            for pane in voice_panels: pane.pack_forget()
            voice_panels[int(indexes[0])].pack(fill='both',expand=True)
        selector.bind('<<ListboxSelect>>',select_voice)
        selector.selection_set(0)
        select_voice()
        tk.Button(win,text='Save all voices and close',command=lambda:(self.speech_toggle(),win.destroy()),
                  bg=C_ACCENT,fg=C_BG,relief='flat',pady=9).pack(fill='x',padx=14,pady=12)
        win.protocol('WM_DELETE_WINDOW',lambda:(self.speech_toggle(),win.destroy()))

    def test_tts_voice(self,index):
        self.speech_toggle()
        try:self.speech.test_voice(index)
        except (RuntimeError,ValueError) as exc:
            messagebox.showwarning('Voice test',str(exc))

    def send_speech_value(self,key,value):
        with self.send_lock:enabled=self.send_enabled.get(key,False)
        if enabled:self.osc.send(key,value)

    def start(self):
        if self.worker and ((self.worker.thread and self.worker.thread.is_alive()) or
                            (self.worker.cap_thread and self.worker.cap_thread.is_alive())):
            messagebox.showinfo('FaceTrack','The previous worker or camera is still shutting down. '
                                'Please click START again once it has stopped.');return
        src=self.source.get().strip()
        if not src:
            messagebox.showerror('Kamera','Enter webcam index (0) or RTSP URL.');return
        try:
            port=int(self.port.get());count=int(self.max_faces.get())
            confidence=float(self.confidence.get());period=float(self.period.get())
            if not 1<=port<=65535:raise ValueError('OSC port out of range.')
            if not 1<=count<=MAX_FACES:raise ValueError('Faces: 1–50.')
            if not .05<=confidence<=.9:raise ValueError('Confidence YOLO: 0.05–0.9.')
            if self.yolo_model.get() not in ('yolo11n.pt','yolo11s.pt','yolo11m.pt'):
                raise ValueError('Select a supported YOLO model.')
            if not .1<=period<=3:raise ValueError('YOLO interval: 0.1–3 sec.')
            if not self.host.get().strip():raise ValueError('Enter OSC destination IP.')
            self.osc.configure(self.host.get().strip(),port)
        except ValueError as e:messagebox.showerror('Ustawienia',str(e));return
        opts={k:v.get() for k,v in self.flags.items()}
        opts.update({'max_faces':count,'confidence':confidence,'yolo_interval':period,
                     'yolo_model':self.yolo_model.get(),'yolo_imgsz':int(self.yolo_imgsz.get()),
                     'analysis_width':int(self.analysis_width.get()),
                     'object_classes':[i for i,on in self.object_classes.items() if on]})
        if opts['enable_age'] and not opts['enable_faces']:
            messagebox.showerror('Modele','Enable MediaPipe for age estimation.');return
        if opts['enable_contact'] and not opts['enable_people']:
            opts['enable_people']=True
            self.flags['enable_people'].set(True)
        self.write_settings()
        if self.flags['tts_enabled'].get():self.speech_toggle()
        self.start_video()
        self.worker=VisionWorker(self,src,opts)
        self.status.set('Starting analysis...')
        self.worker.start()

    def stop(self):
        if self.worker:
            self.worker.stop()
            # Wait for the previous camera/model worker to release its input.
            # Previously STOP returned immediately and START could open a second
            # camera capture while the first one was still running.
            if self.worker.thread and self.worker.thread.is_alive():
                self.worker.thread.join(timeout=2.0)
            if self.worker.cap_thread and self.worker.cap_thread.is_alive():
                self.worker.cap_thread.join(timeout=1.0)
        # Do not stop RTSP here: TD keeps /facetrack and /personN connected.
        self.video_stream.pause()
        if self.video_stream.active:
            self.video_status.set('VIDEO RTSP: ONLINE — camera paused, sending black')
        else:
            self.video_status.set('VIDEO RTSP: disabled')
        self.speech.turn_off()
        with self.send_lock:active=[k for k,on in self.send_enabled.items() if on]
        for k in active:self.osc.send(k,0)
        self.summary.set('FACES 0  |  PEOPLE 0  |  OBJECTS 0  |  CONTACT? 0')
        self.face_details.set('No active analysis.')
        self.status.set('Stopped')

    def send_values(self,values):
        with self.send_lock:keys=[key for key,on in self.send_enabled.items() if on]
        for k in keys:
            if not k.startswith('speech_') and '_speech_' not in k:self.osc.send(k,values.get(k,0))

    def refresh_ui(self):
        try:
            while True:
                kind,detail=self.events.get_nowait()
                if kind=='speech':
                    voice_id,spoken=detail
                    self.speech_preview.set(f'Voice {voice_id}: '+spoken[:160])
                    self.voice_preview[voice_id-1].set('Speaking: '+spoken[:200])
                    continue
                if kind=='rtsp_error':
                    self.rtsp_status.set('RTSP ERROR: '+str(detail))
                    continue
                if kind=='voice_error':
                    voice_id,error=detail
                    self.speech_preview.set(f'Voice error {voice_id}: '+error)
                    self.voice_preview[voice_id-1].set('ERROR: '+error)
                    continue
                if kind=='speech_error':
                    self.speech_preview.set(detail)
                    self.flags['tts_enabled'].set(False)
                    self.speech.turn_off()
                    continue
                if kind=='error':
                    self.status.set('ERROR: '+detail)
                    messagebox.showerror('FaceTrack Studio — engine error',detail)
                else:self.status.set(detail)
        except queue.Empty:pass
        try:
            newest=None
            while True:newest=self.previews.get_nowait()
        except queue.Empty:pass
        if newest is not None:
            img,summary=newest
            self.summary.set(summary)
            if self.worker:self.face_details.set(getattr(self.worker,'last_face_details',''))
            self.render(img)
            if self.worker:self.status.set(self.worker.status+f' | OSC {self.osc.host}:{self.osc.port}'+
                                            (f' | {self.osc.error}' if self.osc.error else ''))
        if self.flags['auto_assign_voices'].get():
            live = self.speech.get_auto_assignments()
            labels = [f'V{i}→P{d["person_id"] or "F"+str(d["face_id"])}' +
                      ('' if d['present'] else ' (paused)')
                      for i,d in sorted(live.items())]
            self.assign_preview.set('Assignment: '+(', '.join(labels) if labels else 'no people'))
        else:
            self.assign_preview.set('Auto Assign: disabled (manual mode)')
        if self.speech.enabled and self.flags['rtsp_enabled'].get() and self.speech.rtsp.active:
            self.rtsp_status.set(self.speech.rtsp_health())
        if (self.flags['video_rtsp_enabled'].get() or self.flags['portraits_rtsp_enabled'].get()):
            if self.video_stream.error:
                self.video_status.set('VIDEO ERROR: '+self.video_stream.error)
            elif self.video_stream.active:
                n=len(self.video_stream.feeds)
                main=self.video_stream.main_feed
                atlas=self.video_stream.atlas_feed
                self.video_status.set(
                    f'VIDEO :{self.video_stream.port}/facetrack | ' +
                    ('PAUSED (RTSP ONLINE) | ' if self.video_stream.paused else '') +
                    f'FFmpeg {main.sent if main else 0} klatek | '
                    f'ATLAS {"ON" if atlas else "OFF"} | individual channels {n}')
        self.root.after(70,self.refresh_ui)

    def render(self,img):
        rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
        h,w=rgb.shape[:2];maxw=max(400,self.preview.winfo_width()-12);maxh=max(330,self.preview.winfo_height()-12)
        scale=min(maxw/w,maxh/h,1.5)
        img_pil=Image.fromarray(rgb)
        if scale!=1:img_pil=img_pil.resize((max(1,int(w*scale)),max(1,int(h*scale))),Image.Resampling.BILINEAR)
        self.last_photo=ImageTk.PhotoImage(img_pil)
        self.preview.configure(image=self.last_photo,text='')

    def close(self):
        self.stop();self.video_stream.stop();self.write_settings()
        self.speech.shutdown()
        self.osc.close();self.root.destroy()


def main():
    root=tk.Tk();Studio(root);root.mainloop()

if __name__=='__main__':main()
