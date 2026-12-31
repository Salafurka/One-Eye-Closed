"""Pure geometry, signals and configuration utilities for FaceTrack Studio."""
from __future__ import annotations
import math
import re

FACE_OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
# MediaPipe coefficients (52 incl neutral), all returned as values in [0,1].
BLENDSHAPES = [
    '_neutral','browDownLeft','browDownRight','browInnerUp','browOuterUpLeft','browOuterUpRight',
    'cheekPuff','cheekSquintLeft','cheekSquintRight','eyeBlinkLeft','eyeBlinkRight',
    'eyeLookDownLeft','eyeLookDownRight','eyeLookInLeft','eyeLookInRight','eyeLookOutLeft','eyeLookOutRight',
    'eyeLookUpLeft','eyeLookUpRight','eyeSquintLeft','eyeSquintRight','eyeWideLeft','eyeWideRight',
    'jawForward','jawLeft','jawOpen','jawRight','mouthClose','mouthDimpleLeft','mouthDimpleRight',
    'mouthFrownLeft','mouthFrownRight','mouthFunnel','mouthLeft','mouthLowerDownLeft',
    'mouthLowerDownRight','mouthPressLeft','mouthPressRight','mouthPucker','mouthRight',
    'mouthRollLower','mouthRollUpper','mouthShrugLower','mouthShrugUpper','mouthSmileLeft',
    'mouthSmileRight','mouthStretchLeft','mouthStretchRight','mouthUpperUpLeft','mouthUpperUpRight',
    'noseSneerLeft','noseSneerRight'
]
EXPRESSIONS = [
    # Low-level visible movements, directly derived from MediaPipe coefficients.
    'smile','sad_like','surprise','brow_down','brow_up','brow_outer_up',
    'blink','blink_left','blink_right','eye_wide','eye_squint','mouth_open',
    'mouth_close','mouth_pucker','mouth_funnel','mouth_frown','mouth_press',
    'mouth_stretch','mouth_dimple','mouth_roll','cheek_puff','cheek_squint',
    'nose_sneer','jaw_left','jaw_right','look_up','look_down','look_left',
    'look_right','angry_like','disgust_like','happy_like','neutral_like',
    'wink_left','wink_right',
    # Expanded appearance patterns, HEURISTIC PROXIES, not actual emotions.
    'fear_like','confused_like','contempt_like','worried_like','skeptical_like',
    'tired_like','focused_like','curious_like','disappointed_like',
    'laugh_like','cry_face_like','grimace_like','smirk_like','pout_like',
    'yawn_like','jaw_tense_like','eyes_closed','lips_closed',
    'smile_left','smile_right','frown_left','frown_right',
    'brow_asymmetry','smile_asymmetry','jaw_shift','eyes_wide_and_mouth_open',
    'speaking_motion_like','kiss_like',
]
# Top-level narrative labels are deliberately called "-like": facial movements
# never establish a person's internal emotion.
EXPRESSION_RANK = (
    'happy_like','sad_like','angry_like','surprise','fear_like','disgust_like',
    'confused_like','contempt_like','worried_like','skeptical_like','tired_like',
    'curious_like','disappointed_like','laugh_like','cry_face_like','grimace_like',
    'smirk_like','pout_like','yawn_like','kiss_like',
)
FEATURES_PL = {
    'smile':'uśmiech', 'happy_like':'uśmiechnięta mimika',
    'sad_like':'mimika przypominająca smutek',
    'angry_like':'mimika przypominająca złość',
    'surprise':'mimika zaskoczenia',
    'fear_like':'mimika przypominająca strach',
    'disgust_like':'mimika przypominająca obrzydzenie',
    'confused_like':'mimika przypominająca zagubienie',
    'contempt_like':'asymetryczny półuśmiech',
    'worried_like':'mimika przypominająca niepokój',
    'skeptical_like':'sceptyczny wyraz twarzy',
    'tired_like':'przymknięte oczy',
    'focused_like':'skupiony wyraz twarzy',
    'curious_like':'zaciekawiony wyraz twarzy',
    'disappointed_like':'opuszczone kąciki ust',
    'laugh_like':'otwarte usta i uśmiech',
    'cry_face_like':'grymas podobny do płaczu (bez detekcji łez)',
    'grimace_like':'grymas', 'smirk_like':'półuśmiech',
    'pout_like':'dzióbek', 'yawn_like':'szeroko otwarte usta',
    'kiss_like':'zaciśnięte, wysunięte usta',
}
EXPRESSION_TRIGGERS = (
    'smile','sad_like','angry_like','surprise','fear_like','disgust_like',
    'confused_like','worried_like','laugh_like','yawn_like','smirk_like',
)

GLOBAL_KEYS = [
    'face_count','face_detected','people_count','person_detected','object_count',
    'people_close','possible_contact','contact_pair_count','contact_confidence',
    'contact_person_a','contact_person_b','close_person_a','close_person_b',
    'face_enter','face_exit','person_enter','person_exit','person_count_changed',
    'first_person_enter','last_person_exit','close_start','close_end','contact_start',
    'contact_end','smile_trigger','blink_trigger','object_appeared',
    'speech_active','speech_playing','speech_seq','speech_duration',
] + [k+'_trigger' for k in EXPRESSION_TRIGGERS if k != 'smile']
FACE_KEYS = ['visible','id','x','y','w','h','age_group','age_confidence','expression_code']
PERSON_KEYS = ['visible','id','x','y','w','h','confidence']
OBJECT_KEYS = ['visible','class_id','confidence','x','y','w','h']
MAX_FACES=50
MAX_PERSONS=50
MAX_OBJECTS=100
AGE_BUCKETS = ('0-2','4-6','8-12','15-20','25-32','38-43','48-53','60+')

# Standard COCO-80 class IDs used by pretrained Ultralytics YOLO11 detection weights.
# 0 = person, other classes can be selected independently in the UI.
COCO_CLASSES = (
    'person','bicycle','car','motorcycle','airplane','bus','train','truck','boat',
    'traffic light','fire hydrant','stop sign','parking meter','bench','bird','cat',
    'dog','horse','sheep','cow','elephant','bear','zebra','giraffe','backpack',
    'umbrella','handbag','tie','suitcase','frisbee','skis','snowboard','sports ball',
    'kite','baseball bat','baseball glove','skateboard','surfboard','tennis racket',
    'bottle','wine glass','cup','fork','knife','spoon','bowl','banana','apple',
    'sandwich','orange','broccoli','carrot','hot dog','pizza','donut','cake',
    'chair','couch','potted plant','bed','dining table','toilet','tv','laptop',
    'mouse','remote','keyboard','cell phone','microwave','oven','toaster','sink',
    'refrigerator','book','clock','vase','scissors','teddy bear','hair drier','toothbrush',
)
COCO_LABEL_PL = {
    0:'osoba',1:'rower',2:'samochód',3:'motocykl',4:'samolot',5:'autobus',
    6:'pociąg',7:'ciężarówka',8:'łódź',13:'ławka',15:'kot',16:'pies',
    39:'butelka',40:'kieliszek',41:'kubek / szklanka',56:'krzesło',
    57:'kanapa',58:'roślina doniczkowa',60:'stół',62:'TV',63:'laptop',
    66:'klawiatura',67:'telefon',73:'książka',
}

def object_class_channels():
    # Names map directly to model classes; all 80 names are supported, but
    # non-person object channels are sent under their own names.
    return tuple((i, sanitize(name)) for i,name in enumerate(COCO_CLASSES) if i != 0)

def class_filter_ids(enable_people, enable_objects, selected):
    if enable_objects:
        wanted={int(x) for x in selected if 1 <= int(x) < len(COCO_CLASSES)}
    else:
        wanted=set()
    if enable_people:wanted.add(0)
    return sorted(wanted)


def sanitize(name):
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')

def mean(s, *keys):
    return sum(float(s.get(k,0)) for k in keys)/len(keys)

def features(raw):
    """Heuristic face movement scores, not emotion diagnoses."""
    s=raw
    f={
        'smile':mean(s,'mouthSmileLeft','mouthSmileRight'),
        'mouth_frown':mean(s,'mouthFrownLeft','mouthFrownRight'),
        'brow_up':s.get('browInnerUp',0),
        'brow_outer_up':mean(s,'browOuterUpLeft','browOuterUpRight'),
        'brow_down':mean(s,'browDownLeft','browDownRight'),
        'blink':mean(s,'eyeBlinkLeft','eyeBlinkRight'),
        'blink_left':s.get('eyeBlinkLeft',0),
        'blink_right':s.get('eyeBlinkRight',0),
        'eye_wide':mean(s,'eyeWideLeft','eyeWideRight'),
        'eye_squint':mean(s,'eyeSquintLeft','eyeSquintRight'),
        'mouth_open':s.get('jawOpen',0),
        'mouth_close':s.get('mouthClose',0),
        'mouth_pucker':s.get('mouthPucker',0),
        'mouth_funnel':s.get('mouthFunnel',0),
        'mouth_press':mean(s,'mouthPressLeft','mouthPressRight'),
        'mouth_stretch':mean(s,'mouthStretchLeft','mouthStretchRight'),
        'mouth_dimple':mean(s,'mouthDimpleLeft','mouthDimpleRight'),
        'mouth_roll':mean(s,'mouthRollLower','mouthRollUpper'),
        'cheek_puff':s.get('cheekPuff',0),
        'cheek_squint':mean(s,'cheekSquintLeft','cheekSquintRight'),
        'nose_sneer':mean(s,'noseSneerLeft','noseSneerRight'),
        'jaw_left':s.get('jawLeft',0),
        'jaw_right':s.get('jawRight',0),
        'look_up':mean(s,'eyeLookUpLeft','eyeLookUpRight'),
        'look_down':mean(s,'eyeLookDownLeft','eyeLookDownRight'),
        'look_left':mean(s,'eyeLookOutLeft','eyeLookInRight'),
        'look_right':mean(s,'eyeLookInLeft','eyeLookOutRight'),
    }
    f.update({
        'eyes_closed':f['blink'],
        'lips_closed':max(f['mouth_close'], f['mouth_press']),
        'smile_left':s.get('mouthSmileLeft',0),
        'smile_right':s.get('mouthSmileRight',0),
        'frown_left':s.get('mouthFrownLeft',0),
        'frown_right':s.get('mouthFrownRight',0),
        'brow_asymmetry':abs(s.get('browOuterUpLeft',0)-s.get('browOuterUpRight',0)),
        'smile_asymmetry':abs(s.get('mouthSmileLeft',0)-s.get('mouthSmileRight',0)),
        'jaw_shift':max(f['jaw_left'],f['jaw_right']),
        'eyes_wide_and_mouth_open':min(f['eye_wide'],f['mouth_open']),
    })
    f.update({
        'sad_like':min(1,0.75*f['mouth_frown'] + 0.25*f['brow_up']),
        'surprise':min(1,0.43*f['mouth_open']+0.4*f['eye_wide']+0.17*f['brow_up']),
        'angry_like':min(1,0.65*f['brow_down']+0.25*f['mouth_press']+0.1*f['nose_sneer']),
        'disgust_like':min(1,0.7*f['nose_sneer']+0.3*f['mouth_frown']),
        'happy_like':min(1,0.9*f['smile']+0.1*f['cheek_squint']),
        'wink_left':max(0,f['blink_left']-0.7*f['blink_right']),
        'wink_right':max(0,f['blink_right']-0.7*f['blink_left']),
    })
    # These patterns are approximate blendshape composites; do not label them
    # as objective emotional states, diagnoses or inferred personal traits.
    f.update({
        'fear_like':min(1, .35*f['eye_wide']+.25*f['brow_up']+.3*f['mouth_stretch']+.1*f['mouth_open']),
        'confused_like':min(1, .35*f['brow_asymmetry']+.35*f['mouth_press']+.3*f['brow_up']),
        'contempt_like':min(1, .65*f['smile_asymmetry']+.35*f['mouth_dimple']),
        'worried_like':min(1, .45*f['brow_up']+.3*f['mouth_press']+.25*f['mouth_frown']),
        'skeptical_like':min(1, .5*f['brow_asymmetry']+.25*f['eye_squint']+.25*f['mouth_press']),
        'tired_like':min(1, .65*f['blink']+.2*f['look_down']+.15*f['mouth_open']),
        'focused_like':min(1, .55*f['eye_squint']+.3*f['brow_down']+.15*f['mouth_press']),
        'curious_like':min(1, .45*f['brow_outer_up']+.35*f['eye_wide']+.2*f['brow_up']),
        'disappointed_like':min(1, .65*f['mouth_frown']+.35*f['look_down']),
        'laugh_like':min(1, .5*f['smile']+.3*f['mouth_open']+.2*f['cheek_squint']),
        'cry_face_like':min(1, .4*f['mouth_frown']+.3*f['brow_up']+.3*f['eye_squint']),
        'grimace_like':min(1, .45*f['mouth_stretch']+.3*f['mouth_press']+.25*f['nose_sneer']),
        'smirk_like':min(1, .7*f['smile_asymmetry']+.3*f['mouth_dimple']),
        'pout_like':min(1, .75*f['mouth_pucker']+.25*f['mouth_funnel']),
        'yawn_like':min(1, .85*f['mouth_open']+.15*f['blink']),
        'jaw_tense_like':min(1, .55*f['mouth_press']+.45*f['mouth_close']),
        'speaking_motion_like':min(1, .65*f['mouth_open']+.35*f['mouth_stretch']),
        'kiss_like':min(1, .8*f['mouth_pucker']+.2*f['mouth_funnel']),
    })
    f['neutral_like'] = max(0,1-max(f['smile'],f['surprise'],f['sad_like'],
             f['angry_like'],f['disgust_like'],f['fear_like'],f['laugh_like']))
    return {k:round(max(0,min(1,float(v))),5) for k,v in f.items()}

def expression_label(f):
    # Dominant visual pattern is useful as a compact HUD label, not a diagnosis.
    # All other features remain available in per-face OSC + UI preview.
    choices=('smile','sad_like','surprise','angry_like','disgust_like',
             'fear_like','confused_like','laugh_like','tired_like','smirk_like',
             'yawn_like','pout_like','worried_like')
    best=max(choices,key=lambda x:f.get(x,0))
    if f.get(best,0) < .32:return 'neutral',0
    return best,choices.index(best)+1

def box_center(b):
    x,y,w,h=b
    return x+w/2,y+h/2

def box_gap(a,b):
    ax,ay,aw,ah=a;bx,by,bw,bh=b
    dx=max(0, bx-(ax+aw), ax-(bx+bw))
    dy=max(0, by-(ay+ah), ay-(by+bh))
    return math.hypot(dx,dy)

def close_pairs(persons, threshold=0.055):
    pairs=[]
    for i,a in enumerate(persons):
        for b in persons[i+1:]:
            gap=box_gap(a['box'],b['box'])
            if gap<threshold: pairs.append((a['id'],b['id'],max(0,1-gap/threshold)))
    return pairs

def possible_contact_pairs(poses, threshold=0.07):
    """Wrist of one subject near other's torso/wrist: visual proxy, not proof of contact.

    poses: [{id, box, keypoints: [(x,y,confidence) in normalized coords]*17}]
    """
    pairs=[]
    for i,a in enumerate(poses):
        for b in poses[i+1:]:
            best=0.0
            for src,dst in ((a,b),(b,a)):
                for wi in (9,10):
                    if len(src.get('keypoints',[]))<=wi:continue
                    wx,wy,wc=src['keypoints'][wi]
                    if wc<0.45:continue
                    for j in (5,6,9,10,11,12):
                        if len(dst.get('keypoints',[]))<=j:continue
                        x,y,c=dst['keypoints'][j]
                        if c<0.45:continue
                        d=math.hypot(wx-x,wy-y)
                        best=max(best,max(0,1-d/threshold))
            if best>0: pairs.append((a['id'],b['id'],best))
    return pairs

class StableTracking:
    def __init__(self, max_age=0.9, threshold=0.23):
        self.tracks={}
        self.next_id=1
        self.max_age=max_age
        self.threshold=threshold

    def reset(self):self.tracks={};self.next_id=1

    def assign(self,detections,now):
        for tid in list(self.tracks):
            if now-self.tracks[tid]['seen']>self.max_age: del self.tracks[tid]
        used=set()
        for det in detections:
            cx,cy=box_center(det['box'])
            best_id=None;best_distance=self.threshold
            for tid,track in self.tracks.items():
                if tid in used:continue
                px,py=box_center(track['box'])
                d=math.hypot(cx-px,cy-py)
                if d<best_distance:best_id=tid;best_distance=d
            if best_id is None:
                best_id=self.next_id;self.next_id+=1
            self.tracks[best_id]={'box':det['box'],'seen':now}
            det['id']=best_id
            used.add(best_id)
        return sorted(detections,key=lambda d:d['id'])

class Hysteresis:
    def __init__(self,on_frames=2,off_frames=3):
        self.on_frames=on_frames;self.off_frames=off_frames
        self.value=False;self.streak=0

    def update(self,observed):
        self.streak=self.streak+1 if bool(observed)!=self.value else 0
        old=self.value
        if self.streak >= (self.on_frames if observed else self.off_frames):
            self.value=bool(observed);self.streak=0
        return self.value,int(not old and self.value),int(old and not self.value)
