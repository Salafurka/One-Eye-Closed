"""Validate actual native bindings and face model, without requiring a camera."""
from pathlib import Path
import sys
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2, numpy as np, tkinter, PIL, imageio_ffmpeg, sounddevice
import win32com.client
import subprocess
import main
p=Path(__file__).resolve().parent/'face_landmarker.task'
opts=vision.FaceLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=str(p)),running_mode=vision.RunningMode.VIDEO,output_face_blendshapes=True)
with vision.FaceLandmarker.create_from_options(opts) as detector:
    detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.zeros((128,128,3),np.uint8)),1)
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-version'],check=True,stdout=subprocess.DEVNULL)
print('CORE OK:',sys.version, 'MediaPipe',mp.__version__,'NumPy',np.__version__,'OpenCV',cv2.__version__)
try:
    t=win32com.client.Dispatch('SAPI.SpVoice'); print('SAPI5 voices:',t.GetVoices().Count)
except Exception as exc: print('WARNING: SAPI5:',exc)
