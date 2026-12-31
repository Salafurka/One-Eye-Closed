"""FaceTrack Studio v8.4: continuous RTSP through camera STOP/START.

The RTSP server and encoders remain alive when camera analysis is paused,
so TouchDesigner does not lose its stream connections on STOP/START.


MediaMTX serves one TCP port; each path has an independent FFmpeg publisher.
Inactive person slots do not spawn encoders until first use. Once a slot has
been opened, its channel remains alive and displays black when no person is
assigned. The 50-slot portrait atlas costs one encoder instead of fifty.
"""
from __future__ import annotations

from pathlib import Path
import os
import socket
import subprocess
import threading
import time

import cv2
import numpy as np
from blob_overlay import paint_blob
from vision_utils import EXPRESSION_RANK, COCO_CLASSES


MAX_PORTRAITS = 50


def fit_letterbox(frame, width=960, height=540):
    if not isinstance(frame,np.ndarray) or frame.ndim!=3 or frame.shape[2]!=3:
        raise ValueError('Oczekiwano klatki BGR HxWx3')
    h,w=frame.shape[:2]
    if not w or not h: raise ValueError('Pusta klatka')
    scale=min(width/w,height/h)
    rw=max(1,min(width,round(w*scale)))
    rh=max(1,min(height,round(h*scale)))
    result=np.zeros((height,width,3),dtype=np.uint8)
    small=cv2.resize(frame,(rw,rh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
    result[(height-rh)//2:(height-rh)//2+rh,(width-rw)//2:(width-rw)//2+rw]=small
    return result


def crop_portrait(frame, person_box, face_box=None, size=320, mode='head',
                  width=None, height=None, return_geometry=False):
    """Track a portrait in any aspect ratio without distorting the original frame.

    Backwards-compatible with the historical square `size` argument. Returns
    (image, crop_rectangle) when return_geometry=True; rectangle coordinates
    describe the padded region in the source camera image.
    """
    out_w=int(width if width is not None else size)
    out_h=int(height if height is not None else size)
    if out_w<2 or out_h<2:raise ValueError('Portrait width/height must be >= 2')
    h,w=frame.shape[:2]
    if face_box is not None and mode in ('face','head'):
        x,y,bw,bh=face_box
        cx=x+bw/2
        if mode=='face':
            cy=y+bh/2; extent=max(bw*1.55*w,bh*1.75*h)
        else:
            cy=y+bh*1.15;extent=max(bw*2.9*w,bh*3.6*h)
    else:
        x,y,bw,bh=person_box
        cx=x+bw/2
        if mode=='body':
            cy=y+bh/2;extent=max(bw*w*1.16,bh*h*1.16)
        else:
            cy=y+bh*.31;extent=max(bw*w*1.0,bh*h*.7)
    ratio=out_w/out_h
    crop_w=max(24.,float(extent)*(ratio**.5))
    crop_h=max(24.,float(extent)/(ratio**.5))
    pix_x=cx*w;pix_y=cy*h
    x0=int(round(pix_x-crop_w/2));y0=int(round(pix_y-crop_h/2))
    x1=max(x0+1,int(round(pix_x+crop_w/2)))
    y1=max(y0+1,int(round(pix_y+crop_h/2)))
    canvas=np.zeros((y1-y0,x1-x0,3),np.uint8)
    xx0=max(0,x0);yy0=max(0,y0);xx1=min(w,x1);yy1=min(h,y1)
    if xx1>xx0 and yy1>yy0:
        canvas[yy0-y0:yy1-y0,xx0-x0:xx1-x0]=frame[yy0:yy1,xx0:xx1]
    interp=cv2.INTER_AREA if (x1-x0)>out_w or (y1-y0)>out_h else cv2.INTER_LINEAR
    result=cv2.resize(canvas,(out_w,out_h),interpolation=interp)
    return (result,(x0,y0,x1,y1)) if return_geometry else result


def _bgr(hex_color, default='#39e0ce'):
    try:
        s=str(hex_color or default).lstrip('#')
        if len(s)!=6:raise ValueError()
        return tuple(int(s[i:i+2],16) for i in (4,2,0))
    except (ValueError,TypeError):return _bgr(default,default) if hex_color!=default else (206,224,57)


def _tag_text_size(text, font, scale, thick):
    (w, h), baseline = cv2.getTextSize(text, font, scale, thick)
    return w, h, baseline


def _draw_box_tag(image, box, tokens, color, *, kind='object', occupied=None):
    """Attach a readable tag to its *cropped* bounding box.

    The main preview attaches YOLO class/confidence and face-expression labels
    to their boxes. Portrait RTSP must do the same after crop/resize, not write
    an unrelated text banner at the top of the entire portrait.
    """
    if box is None:
        return None
    H, W = image.shape[:2]
    if H < 42 or W < 70:
        return None
    x0, y0 = box[0]
    x1, y1 = box[1]
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = max(.21, min(.55, W / 685., H / 900.))
    thickness = 1
    hpad, vpad = 5, 3
    available = max(20, W - 2 * (hpad + 3))

    # Keep each value next to its own box; wrap at a word boundary instead of
    # placing all values in a non-scaling banner across the top of the crop.
    lines = []
    for token in [str(t) for t in tokens if str(t).strip()]:
        if lines and _tag_text_size(lines[-1] + ' ' + token, font, scale, thickness)[0] <= available:
            lines[-1] += ' ' + token
        else:
            lines.append(token)
    fitted = []
    for line in lines[:3]:
        if _tag_text_size(line,font,scale,thickness)[0] > available:
            while len(line) > 5 and _tag_text_size(line + '~',font,scale,thickness)[0] > available:
                line = line[:-1]
            line = line.rstrip() + '~'
        fitted.append(line)
    if not fitted:
        return None
    _, th, baseline = _tag_text_size('Ag',font,scale,thickness)
    line_h = max(11, th + baseline + 2)
    card_h = len(fitted) * line_h + 2 * vpad
    card_w = min(W-4, max(_tag_text_size(t,font,scale,thickness)[0] for t in fitted) + 2*hpad)
    if card_h >= H - 4:
        return None

    # YOLO labels are inside the top-left box edge, PERSON above when possible,
    # and expression cards immediately above their corresponding face box.
    if kind == 'object':
        vertical_candidates = [y0 + 2, y0 - card_h - 3, y1 + 3]
    else:
        vertical_candidates = [y0 - card_h - 3, y0 + 4, y1 + 3]
    occupied = occupied if occupied is not None else []
    left = max(2, min(W - card_w - 2, x0))
    chosen = None
    for y in vertical_candidates:
        if not (2 <= y and y+card_h <= H-2):
            continue
        rect = (left,int(y),left+card_w,int(y)+card_h)
        if not any(not (rect[2]+2 <= prev[0] or prev[2]+2 <= rect[0] or
                        rect[3]+2 <= prev[1] or prev[3]+2 <= rect[1]) for prev in occupied):
            chosen = rect
            break
    if chosen is None:
        y = max(2, min(H-card_h-2, vertical_candidates[0]))
        chosen=(left,int(y),left+card_w,int(y)+card_h)
    L,T,R,B = chosen
    if kind == 'face':
        patch=image[T:B,L:R]
        background=np.full_like(patch,(27,32,37))
        cv2.addWeighted(background,.85,patch,.15,0,dst=patch)
        # Yellow accent like the face-label marker in the main stream.
        cv2.rectangle(image,(L,T),(L+2,B-1),(64,213,234),-1)
        text_color=(247,247,247)
    else:
        # Lightweight dark strip makes YOLO labels readable on bright images.
        patch=image[T:B,L:R]
        background=np.full_like(patch,(20,23,26))
        cv2.addWeighted(background,.69,patch,.31,0,dst=patch)
        text_color=color
    for i,line in enumerate(fitted):
        cv2.putText(image,line,(L+hpad,T+vpad+th+i*line_h),font,scale,
                    text_color,thickness,cv2.LINE_AA)
    occupied.append(chosen)
    return chosen


def draw_portrait_caption(portrait, face, box=None, occupied=None):
    """Place the same top-ranked expression features beside the FACE box.

    With no box (legacy direct API), use the face bounding box only when it can
    be inferred; callers should pass the cropped face coordinates explicitly.
    """
    if not face:
        return portrait
    feats = face.get('features') or {}
    scored = sorted(((key,float(feats.get(key,0))) for key in EXPRESSION_RANK),
                    key=lambda it:it[1],reverse=True)[:2]
    parts = [f'{k}:{value:.2f}' for k,value in scored if value>.22]
    if not parts:
        parts = [str(face.get('expression') or 'neutral')]
    if box is None:
        H,W=portrait.shape[:2]
        # Maintain a safe fallback for external callers with no transform.
        box=((W//3,H//3),(W*2//3,H*2//3))
    _draw_box_tag(portrait,box,[f'F{face.get("id",0)}',*parts],(247,247,247),
                  kind='face',occupied=occupied)
    return portrait


def portrait_with_annotations(frame, person, face, objects, size, mode, width, height,
                              overlays=None, style=None):
    """Draw selected YOLO/MediaPipe overlays in coordinates of the *cropped* portrait.

    This remains independent of the overlays selected for the main /facetrack feed.
    """
    face_box=face['box'] if face else None
    portrait, region=crop_portrait(frame,person['box'],face_box,size,mode,width,height,True)
    overlays=overlays or {};style=style or {}
    W,H=portrait.shape[1],portrait.shape[0]
    x0,y0,x1,y1=region
    src_h,src_w=frame.shape[:2]
    def thickness_for(name):
        try:return max(1,min(12,int(style.get(name,style.get('thickness',2)))))
        except (TypeError,ValueError):return 2
    face_thick=thickness_for('face_thickness')
    person_thick=thickness_for('person_thickness')
    obj_thick=thickness_for('object_thickness')
    def trans(px,py):
        return (int(round((px-x0)*W/max(1,x1-x0))),int(round((py-y0)*H/max(1,y1-y0))))
    def box_to_rect(box):
        x,y,w,h=box
        ax,ay=trans(x*src_w,y*src_h)
        bx,by=trans((x+w)*src_w,(y+h)*src_h)
        if bx<0 or by<0 or ax>=W or ay>=H:return None
        return (max(0,ax),max(0,ay)),(min(W-1,bx),min(H-1,by))
    def put_rect(box,color,thickness):
        bb=box_to_rect(box)
        if bb and bb[0][0]<bb[1][0] and bb[0][1]<bb[1][1]:
            cv2.rectangle(portrait,*bb,color,thickness,cv2.LINE_AA)
    if face and overlays.get('blob_fill'):
        points=face.get('landmarks',[])
        outline=[]
        if points:
            try:
                from vision_utils import FACE_OVAL
                if max(FACE_OVAL)<len(points):
                    for i in FACE_OVAL:
                        p=points[i]
                        fx=float(p.x) if hasattr(p,'x') else float(p[0])
                        fy=float(p.y) if hasattr(p,'y') else float(p[1])
                        outline.append(trans(fx*src_w,fy*src_h))
            except (ValueError,TypeError,IndexError,AttributeError):
                outline=[]
        bb=box_to_rect(face['box'])
        rect=(bb[0][0],bb[0][1],bb[1][0],bb[1][1]) if bb else None
        # 'Global' inherits the CAMERA opacity; each portrait can override it.
        opacity=overlays.get('blob_opacity',style.get('blob_opacity',27))
        if opacity in (None,'Global','global',''):
            opacity=style.get('blob_opacity',27)
        paint_blob(portrait,outline,_bgr(style.get('blob_color','#1edc96')),
                   opacity,rect)
    label_jobs=[]
    tag_occupied=[]
    if overlays.get('yolo'):
        person_color=_bgr(style.get('person_color','#2ddc46'))
        object_color=_bgr(style.get('object_color','#fa9132'))
        put_rect(person['box'],person_color,person_thick)
        pbb=box_to_rect(person['box'])
        if pbb:
            label_jobs.append(('person',pbb,[f'PERSON {person.get("id",0)}'],person_color))
        for obj in objects:
            bb=box_to_rect(obj['box'])
            if bb:
                put_rect(obj['box'],object_color,obj_thick)
                try: class_id=int(obj.get('class_id',-1))
                except (TypeError,ValueError): class_id=-1
                label=COCO_CLASSES[class_id] if 0 <= class_id < len(COCO_CLASSES) else str(class_id)
                confidence=obj.get('confidence',None)
                if confidence is not None:
                    try: label+=f' {float(confidence):.2f}'
                    except (ValueError,TypeError):pass
                label_jobs.append(('object',bb,[label],object_color))
    if face and overlays.get('mediapipe'):
        color=_bgr(style.get('face_color','#41c8ff'))
        put_rect(face['box'],color,face_thick)
        points=face.get('landmarks',[])
        if points:
            try:
                from vision_utils import FACE_OVAL
                if max(FACE_OVAL)<len(points):
                    pts=np.array([trans((points[i].x if hasattr(points[i],'x') else points[i][0])*src_w,
                                        (points[i].y if hasattr(points[i],'y') else points[i][1])*src_h)
                                  for i in FACE_OVAL],np.int32)
                    cv2.polylines(portrait,[pts],True,color,face_thick,cv2.LINE_AA)
            except (ValueError,TypeError,IndexError):pass
    # Mesh dots are INDEPENDENT from MediaPipe outlines and Blob Fill.
    if face and overlays.get('mesh_dots'):
        color=_bgr(style.get('mesh_color','#41e0d0'))
        radius=max(1,min(3,int(min(W,H)/240)))
        for p in face.get('landmarks',[])[::3]:
            try:
                px=float(p.x) if hasattr(p,'x') else float(p[0])
                py=float(p.y) if hasattr(p,'y') else float(p[1])
                dx,dy=trans(px*src_w,py*src_h)
                if 0<=dx<W and 0<=dy<H:
                    cv2.circle(portrait,(dx,dy),radius,color,-1,cv2.LINE_AA)
            except (TypeError,ValueError,IndexError,AttributeError):
                continue
    # Paint tags LAST so YOLO rectangles and mesh dots never cover the text.
    # Each tag follows its own transformed/cropped box, not the portrait top.
    for kind,bb,tokens,color in label_jobs:
        _draw_box_tag(portrait,bb,tokens,color,kind=kind,occupied=tag_occupied)
    if face and overlays.get('expressions'):
        draw_portrait_caption(portrait,face,box_to_rect(face['box']),tag_occupied)
    return portrait


def _center(box):
    x,y,w,h=box
    return x+w/2,y+h/2


def matching_face(person_box, faces):
    """Find the closest face with centre inside top 2/3 of person bbox."""
    px,py,pw,ph=person_box
    ideal=(px+pw/2,py+ph*.18)
    best=None;score=1e9
    for face in faces:
        fx,fy=_center(face['box'])
        if px-.04<=fx<=px+pw+.04 and py-.04<=fy<=py+ph*.72:
            d=((fx-ideal[0])/(pw+.05))**2+((fy-ideal[1])/(ph+.05))**2
            if d<score:best=face;score=d
    return best


class PortraitSlots:
    """Stable person ID -> output slot 1..N. Recycle only after TTL.

    This keeps video URL /personN from changing when detections reorder.
    It does not guarantee reidentification after long occlusion or crossing.
    """
    def __init__(self, capacity=50, missing_ttl=2.5):
        self.capacity=max(1,min(MAX_PORTRAITS,int(capacity)))
        self.missing_ttl=float(missing_ttl)
        self.slots={} # slot -> {key,last_seen,person_id,face_id,visible,box,face_box}

    def update(self, persons, faces, now):
        persons=list(persons or []);faces=list(faces or [])
        detections=[]
        if persons:
            for p in persons:
                face=matching_face(p['box'],faces)
                detections.append({'key':('person',int(p['id'])),
                    'person_id':int(p['id']), 'face_id':int(face['id']) if face else 0,
                    'box':p['box'],'face_box':face['box'] if face else None})
        else:
            # Fallback works with MediaPipe-only, where person detection is off.
            for face in faces:
                detections.append({'key':('face',int(face['id'])),
                    'person_id':0,'face_id':int(face['id']),
                    'box':face['box'],'face_box':face['box']})
        live={d['key'] for d in detections}
        for slot,info in list(self.slots.items()):
            if info['key'] not in live:
                info['visible']=False
                info['face_id']=0
                if now-info['last_seen']>self.missing_ttl:
                    del self.slots[slot]
        known={info['key']:slot for slot,info in self.slots.items()}
        for det in detections:
            slot=known.get(det['key'])
            if slot is None:
                slot=next((n for n in range(1,self.capacity+1) if n not in self.slots),None)
            if slot is None:continue
            prev=self.slots.get(slot)
            if prev and prev['key']==det['key']:
                # Stabilise the moving portrait crop; don't swap identity.
                old=prev['box']; new=det['box']
                det['box']=tuple(0.62*a+0.38*b for a,b in zip(old,new))
                if det['face_box'] is not None and prev.get('face_box') is not None:
                    det['face_box']=tuple(0.62*a+0.38*b for a,b in zip(prev['face_box'],det['face_box']))
            self.slots[slot]={**det,'last_seen':now,'visible':True}
            known[det['key']]=slot
        return {s:dict(data) for s,data in self.slots.items()}


def make_atlas(crops, tile=128):
    """50 tiles in 10 columns x 5 rows, fixed even dimensions for H.264."""
    atlas=np.zeros((tile*5,tile*10,3),np.uint8)
    for slot,img in crops.items():
        if not 1<=slot<=50:continue
        ix=(slot-1)%10;iy=(slot-1)//10
        h,w=img.shape[:2]
        if (h,w)!=(tile,tile):img=fit_letterbox(img,tile,tile)
        atlas[iy*tile:(iy+1)*tile,ix*tile:(ix+1)*tile]=img
    return atlas


class FFmpegFeed:
    """A single continuous stream with latest-only buffer, never blocking vision."""
    def __init__(self, ffmpeg, logs, port, name, width, height, fps, flags=0):
        self.ffmpeg=str(ffmpeg);self.logs=Path(logs);self.port=int(port)
        self.name=str(name);self.width=int(width);self.height=int(height);self.fps=int(fps)
        self.flags=flags;self.proc=None;self.log=None;self.thread=None
        self.stop_evt=threading.Event();self.lock=threading.Lock()
        self.latest=None;self.sent=0;self.error='';self.started=0

    def command(self):
        return [self.ffmpeg,'-hide_banner','-nostdin','-loglevel','warning',
            '-f','rawvideo','-pix_fmt','bgr24','-s',f'{self.width}x{self.height}',
            '-r',str(self.fps),'-i','pipe:0','-an',
            '-c:v','libx264','-preset','ultrafast','-tune','zerolatency',
            '-pix_fmt','yuv420p','-g',str(max(1,self.fps)), '-bf','0',
            '-f','rtsp','-rtsp_transport','tcp',
            f'rtsp://127.0.0.1:{self.port}/{self.name}']

    def start(self):
        self.logs.mkdir(parents=True,exist_ok=True)
        self.stop_evt.clear();self.sent=0;self.error='';self.started=time.monotonic()
        self.log=open(self.logs/(f'ffmpeg_{self.name}.log'),'ab',buffering=0)
        self.proc=subprocess.Popen(self.command(),stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,stderr=self.log,bufsize=0,creationflags=self.flags)
        self.thread=threading.Thread(target=self._run,daemon=True,name='RTSP-'+self.name)
        self.thread.start()

    def submit(self,frame):
        if self.stop_evt.is_set():return
        if frame.shape!=(self.height,self.width,3):
            frame=fit_letterbox(frame,self.width,self.height)
        with self.lock:self.latest=frame.copy()

    def _run(self):
        blank=np.zeros((self.height,self.width,3),np.uint8)
        rendered=blank
        tick=time.monotonic()
        try:
            while not self.stop_evt.is_set():
                with self.lock:
                    frame=self.latest
                    self.latest=None
                if frame is not None:rendered=frame
                if self.proc is None or self.proc.poll() is not None:
                    raise RuntimeError(f'FFmpeg zakończony przed publikacją /{self.name}')
                self.proc.stdin.write(rendered.tobytes())
                self.sent+=1
                tick+=1/max(1,self.fps)
                wait=tick-time.monotonic()
                if wait>0:self.stop_evt.wait(wait)
                elif wait<-.4:tick=time.monotonic()
        except (OSError,BrokenPipeError,RuntimeError) as exc:
            if not self.stop_evt.is_set():self.error=str(exc)
        finally:
            self.stop_evt.set()

    def stop(self):
        self.stop_evt.set()
        if self.proc is not None:
            try:
                if self.proc.poll() is None:self.proc.terminate()
                self.proc.wait(timeout=2)
            except Exception:
                try:self.proc.kill();self.proc.wait(timeout=1)
                except Exception:pass
            try:
                if self.proc.stdin:self.proc.stdin.close()
            except Exception:pass
        if self.thread is not None and self.thread is not threading.current_thread():
            self.thread.join(timeout=2)
        self.thread=None;self.proc=None
        if self.log:
            try:self.log.close()
            except Exception:pass
        self.log=None


class VideoRTSPPublisher:
    """RTSP main video + optional atlas + independent person1..person50 paths."""
    def __init__(self,root):
        self.root=Path(root);self.runtime=self.root/'rtsp_runtime';self.logs=self.runtime/'logs'
        self.port=8555;self.fps=15;self.width=960;self.height=540
        self.server=None;self.server_log=None
        self.active=False;self._error='';self.sent=0;self.latest=None
        self.guard=threading.RLock();self.main_feed=None;self.atlas_feed=None
        self.portrait_enabled=False;self.max_portraits=50;self.portrait_size=256
        self.portrait_width=256;self.portrait_height=256;self.overlay_slots={};self.overlay_style={};self.blob_opacity_slots={}
        self.atlas_tile=128;self.portrait_fps=10;self.portrait_mode='head';self.prewarm=5
        self.feeds={};self.slots=PortraitSlots()
        self.scene=None;self.scene_lock=threading.Lock()
        self.portrait_thread=None;self.stop_evt=threading.Event()
        self.paused=False
        self._started_config=None
        self._lifecycle_lock=threading.RLock()

    @property
    def error(self):
        if self._error:return self._error
        if self.server is not None and self.server.poll() is not None:
            return 'MediaMTX VIDEO zakończył działanie; sprawdź mediamtx_video.log'
        for feed in ([self.main_feed,self.atlas_feed]+list(self.feeds.values())):
            if feed is not None and feed.error:
                return feed.error+' — sprawdź ffmpeg_'+feed.name+'.log'
        return ''

    def _binary(self):
        name=self.runtime/'mediamtx.exe'
        if not name.exists():raise RuntimeError('Brak MediaMTX. Uruchom INSTALL_RTSP.bat.')
        return name

    def _ffmpeg(self):
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception as exc:
            raise RuntimeError('Brak imageio-ffmpeg. Uruchom INSTALL_RTSP.bat.') from exc

    def _config(self,port):
        self.runtime.mkdir(parents=True,exist_ok=True)
        config=self.runtime/f'facetrack_video_mediamtx_{port}.yml'
        lines=['logLevel: info','rtsp: true','rtspTransports: [tcp]',
               f'rtspAddress: :{port}','rtmp: false','hls: false',
               'webrtc: false','srt: false','moq: false', 'paths:',
               '  facetrack:','    source: publisher',
               '  portraits:','    source: publisher']
        for i in range(1,51):
            lines.extend([f'  person{i}:','    source: publisher'])
        config.write_text('\n'.join(lines)+'\n',encoding='utf-8')
        return config

    def _command(self,ffmpeg):
        # Compatibility with v8.2 diagnostics/tests.
        return FFmpegFeed(ffmpeg,self.logs,self.port,'facetrack',self.width,self.height,self.fps).command()

    def _launch(self,name,width,height,fps):
        feed=FFmpegFeed(self._ffmpeg(),self.logs,self.port,name,width,height,fps,
                        getattr(subprocess,'CREATE_NO_WINDOW',0))
        feed.start()
        return feed

    def start(self,port=8555,width=960,fps=15,portraits_enabled=False,
              max_portraits=50,portrait_size=256,portrait_fps=10,portrait_mode='head',prewarm=5,
              portrait_width=None,portrait_height=None,overlay_slots=None,overlay_style=None,blob_opacity_slots=None):
        port=int(port);width=int(width);fps=int(fps)
        max_portraits=int(max_portraits);portrait_size=int(portrait_size);portrait_fps=int(portrait_fps);prewarm=int(prewarm)
        portrait_width=int(portrait_width if portrait_width is not None else portrait_size)
        portrait_height=int(portrait_height if portrait_height is not None else portrait_size)
        if not 1<=port<=65535:raise ValueError('Port RTSP video: 1–65535')
        if width not in (640,960,1280,1920):raise ValueError('Szerokość: 640/960/1280/1920')
        if fps not in (10,15,20,25,30):raise ValueError('Video FPS: 10/15/20/25/30')
        if not 1<=max_portraits<=50:raise ValueError('Maksymalnie 50 portretów')
        if not (64<=portrait_width<=1920 and 64<=portrait_height<=1920 and portrait_width%2==0 and portrait_height%2==0):
            raise ValueError('Portrait width and height must be even, between 64 and 1920')
        if portrait_fps not in (5,10,15):raise ValueError('FPS portretów: 5/10/15')
        if not 0<=prewarm<=max_portraits:raise ValueError('Wstępnie aktywne kanały: 0..max portretów')
        if portrait_mode not in ('face','head','body'):raise ValueError('Tryb: face/head/body')
        # Keep MediaMTX and FFmpeg sessions alive across normal camera STOP/START.
        # Recreate them only if parameters changed or a publisher actually died.
        requested=(port,width,fps,bool(portraits_enabled),max_portraits,
                   portrait_width,portrait_height,portrait_fps,portrait_mode,prewarm)
        # Accept a v8.4 in-process configuration when portrait channels are off.
        # The old tuple used a single square portrait size.
        old_requested=(port,width,fps,bool(portraits_enabled),max_portraits,
                       portrait_width,portrait_fps,portrait_mode,prewarm)
        same_config=(self._started_config==requested or
                     (not portraits_enabled and self._started_config==old_requested))
        with self._lifecycle_lock:
            if (self.active and same_config and
                    self.server is not None and self.server.poll() is None and
                    self.main_feed is not None and not self.main_feed.error and
                    self.main_feed.proc is not None and self.main_feed.proc.poll() is None and
                    (not portraits_enabled or
                     (self.atlas_feed is not None and not self.atlas_feed.error and
                      self.atlas_feed.proc is not None and self.atlas_feed.proc.poll() is None))):
                self.resume()
                return True  # reuse the running stream; no RTSP reconnect in TD
            self.stop()
            self._ffmpeg();binary=self._binary()
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
            s.settimeout(.3)
            if s.connect_ex(('127.0.0.1',port))==0:
                raise RuntimeError(f'Port RTSP {port} jest już zajęty. Zatrzymaj stary FaceTrack.')
        self.port=port;self.width=width;self.height=width*9//16;self.fps=fps
        self.portrait_enabled=bool(portraits_enabled)
        self.max_portraits=max_portraits;self.portrait_size=portrait_size
        self.portrait_width=portrait_width;self.portrait_height=portrait_height
        self.overlay_slots=dict(overlay_slots or {});self.overlay_style=dict(overlay_style or {});self.blob_opacity_slots=dict(blob_opacity_slots or {})
        self.portrait_fps=portrait_fps;self.portrait_mode=portrait_mode;self.prewarm=prewarm
        self.slots=PortraitSlots(max_portraits)
        self._error='';self.stop_evt.clear();self.active=False;self.sent=0;self.paused=False
        self.logs.mkdir(parents=True,exist_ok=True)
        try:
            self.server_log=open(self.logs/('mediamtx_video.log' if port==8555 else f'mediamtx_video_{port}.log'),'ab',buffering=0)
            self.server=subprocess.Popen([str(binary),str(self._config(port))],cwd=str(self.runtime),
                stdout=self.server_log,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            ready=False
            for _ in range(70):
                if self.server.poll() is not None:break
                with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
                    s.settimeout(.1)
                    if s.connect_ex(('127.0.0.1',port))==0:
                        ready=True;break
                time.sleep(.08)
            if not ready:raise RuntimeError('MediaMTX VIDEO nie wystartował. Sprawdź rtsp_runtime/logs/mediamtx_video.log')
            self.main_feed=self._launch('facetrack',self.width,self.height,self.fps)
            self.active=True
            self._started_config=requested
            if self.portrait_enabled:
                self.atlas_feed=self._launch('portraits',self.atlas_tile*10,self.atlas_tile*5,self.portrait_fps)
                for slot in range(1,self.prewarm+1):
                    self.feeds[slot]=self._launch(f'person{slot}',self.portrait_width,self.portrait_height,self.portrait_fps)
                self.portrait_thread=threading.Thread(target=self._portraits_loop,daemon=True,name='Portrait Composer')
                self.portrait_thread.start()
            # Detect instant FFmpeg failure before claiming RTSP is ready.
            time.sleep(.22)
            # MediaMTX can open RTSP and then exit while trying to bind
            # another listener. Do not report an active stream if it died.
            if self.server is None or self.server.poll() is not None:
                raise RuntimeError('MediaMTX VIDEO zamknal sie po otwarciu portu RTSP. '
                                   'Sprawdz rtsp_runtime/logs/mediamtx_video.log')
            if self.main_feed.error or (self.main_feed.proc and self.main_feed.proc.poll() is not None):
                raise RuntimeError(self.main_feed.error or 'FFmpeg VIDEO nie publikuje /facetrack (ffmpeg_facetrack.log)')
        except Exception as exc:
            self._error=str(exc)
            self.stop()
            raise

    def pause(self):
        """Pause camera processing without tearing down published RTSP streams.

        Always transmit black frames while paused, keeping all existing TD
        Video Stream In TOP sessions connected and avoiding a stale face image.
        """
        with self._lifecycle_lock:
            if not self.active:return
            self.paused=True
            black=np.zeros((self.height,self.width,3),np.uint8)
            with self.guard:
                self.latest=black.copy()
                self.slots=PortraitSlots(self.max_portraits)
            if self.main_feed:self.main_feed.submit(black)
            if self.portrait_enabled:
                with self.scene_lock:
                    self.scene=(black.copy(),[],[],[])
                if self.atlas_feed:
                    self.atlas_feed.submit(np.zeros((self.atlas_tile*5,self.atlas_tile*10,3),np.uint8))
                blank_portrait=np.zeros((self.portrait_height,self.portrait_width,3),np.uint8)
                for feed in list(self.feeds.values()):feed.submit(blank_portrait)

    def resume(self):
        """Resume using the same RTSP connections; new frames arrive from worker."""
        self.paused=False

    def submit(self,frame):
        if not self.active or self.paused or self.stop_evt.is_set():return
        with self.guard:
            self.latest=frame.copy()
        if self.main_feed:
            try:self.main_feed.submit(fit_letterbox(frame,self.width,self.height))
            except (ValueError,cv2.error) as exc:self._error=str(exc)
        self.sent=self.main_feed.sent if self.main_feed else 0

    def submit_people(self,raw_frame,persons,faces,objects=None):
        if not (self.active and self.portrait_enabled) or self.paused or self.stop_evt.is_set():return
        # Minimal metadata only; MediaPipe landmarks aren't required for crops.
        def skinny(items):
            return [{'id':int(d['id']),'box':tuple(d['box']),
                     'landmarks':[(float(p.x),float(p.y)) for p in d.get('landmarks',[])] if d.get('landmarks') else [],
                     'expression':d.get('expression','neutral'),
                     'features':{str(k):float(v) for k,v in d.get('features',{}).items()}} for d in items]
        with self.scene_lock:
            self.scene=(raw_frame.copy(),skinny(persons),skinny(faces),
                        [{'box':tuple(d['box']),'class_id':d.get('class_id',0),
                          'confidence':d.get('confidence',None)} for d in (objects or [])])

    def _portraits_loop(self):
        current=None;tick=time.monotonic()
        black=np.zeros((self.portrait_height,self.portrait_width,3),np.uint8)
        try:
            while not self.stop_evt.is_set():
                if self.paused:
                    # Hold the black RTSP frames sent by pause(); never redraw
                    # a cached pre-STOP portrait during the pause interval.
                    current=None
                    with self.scene_lock:self.scene=None
                else:
                    with self.scene_lock:
                        if self.scene is not None:
                            current=self.scene
                            self.scene=None
                if current is not None and not self.paused:
                    frame,persons,faces,objects=current
                    now=time.monotonic()
                    with self.guard:
                        mapping=self.slots.update(persons,faces,now)
                    crops={}
                    for slot,info in mapping.items():
                        if info['visible']:
                            face=next((f for f in faces if f['id']==info['face_id']),None)
                            person=next((p for p in persons if p['id']==info['person_id']),None)
                            if person is None:person={'box':info['box'],'id':0}
                            setting=dict(self.overlay_slots.get(str(slot), self.overlay_slots.get(slot,{})))
                            setting['blob_opacity']=self.blob_opacity_slots.get(str(slot),'Global')
                            if any(setting.get(k,False) for k in ('yolo','mediapipe','mesh_dots','expressions','blob_fill')):
                                crops[slot]=portrait_with_annotations(frame,person,face,objects,
                                    self.portrait_size,self.portrait_mode,self.portrait_width,
                                    self.portrait_height,setting,self.overlay_style)
                            else:
                                crops[slot]=crop_portrait(frame,info['box'],info['face_box'],
                                    self.portrait_size,self.portrait_mode,
                                    self.portrait_width,self.portrait_height)
                    # Always produce a 50-slot atlas; inactive slots are black.
                    if self.atlas_feed:
                        atlas_crops={slot:cv2.resize(img,(self.atlas_tile,self.atlas_tile),
                            interpolation=cv2.INTER_AREA) for slot,img in crops.items()}
                        self.atlas_feed.submit(make_atlas(atlas_crops,self.atlas_tile))
                    # Start person streams lazily at first detection; later they stay
                    # connected while transmitting black during empty slots.
                    for slot,img in crops.items():
                        if slot not in self.feeds:
                            try:self.feeds[slot]=self._launch(f'person{slot}',
                                  self.portrait_width,self.portrait_height,self.portrait_fps)
                            except (OSError,RuntimeError) as exc:
                                self._error=f'person{slot}: {exc}'
                                continue
                    for slot,feed in list(self.feeds.items()):
                        feed.submit(crops.get(slot,black))
                tick+=1/self.portrait_fps
                delay=tick-time.monotonic()
                if delay>0:self.stop_evt.wait(delay)
                elif delay<-.5:tick=time.monotonic()
        except (ValueError,OSError,cv2.error) as exc:
            if not self.stop_evt.is_set():self._error='Portrety: '+str(exc)

    def portrait_info(self):
        # This is a snapshot for OSC; do not mutate mapping from other threads.
        with self.guard:
            return {slot:{'visible':int(v['visible']),
                           'person_id':v['person_id'],'face_id':v['face_id']}
                    for slot,v in self.slots.slots.items()}

    def stop(self):
        self.active=False;self.stop_evt.set()
        if self.portrait_thread and self.portrait_thread is not threading.current_thread():
            self.portrait_thread.join(timeout=2)
        self.portrait_thread=None
        feeds=[self.main_feed,self.atlas_feed]+list(self.feeds.values())
        for f in feeds:
            if f:f.stop()
        self.feeds.clear();self.main_feed=None;self.atlas_feed=None
        if self.server:
            try:
                if self.server.poll() is None:self.server.terminate()
                self.server.wait(timeout=2)
            except Exception:
                try:self.server.kill();self.server.wait(timeout=1)
                except Exception:pass
        self.server=None
        if self.server_log:
            try:self.server_log.close()
            except Exception:pass
        self.server_log=None
        self.scene=None;self.slots=PortraitSlots(self.max_portraits)
        self.paused=False;self._started_config=None

    def url(self,host='127.0.0.1'):
        return f'rtsp://{host}:{self.port}/facetrack'

    def portrait_url(self,slot,host='127.0.0.1'):
        slot=int(slot)
        if not 1<=slot<=50:raise ValueError('Slot 1..50')
        return f'rtsp://{host}:{self.port}/person{slot}'

    def atlas_url(self,host='127.0.0.1'):
        return f'rtsp://{host}:{self.port}/portraits'
