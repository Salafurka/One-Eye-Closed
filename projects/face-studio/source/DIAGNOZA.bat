@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title FaceTrack Studio v8 - Diagnostyka
 echo === Python w systemie ===
py --list 2>nul
python --version 2>nul
 echo === Python w tej aplikacji ===
if not exist .venv\Scripts\python.exe (
  echo [BLAD] Brak .venv - uruchom INSTALL.bat
  pause
  exit /b 1
)
.venv\Scripts\python.exe --version
.venv\Scripts\python.exe -m pip --version
.venv\Scripts\python.exe -c "import sys,mediapipe,cv2,numpy,PIL,tkinter; from mediapipe.tasks.python import vision; print('OK - core',sys.executable)"
if exist .venv_yolo\Scripts\python.exe (.venv_yolo\Scripts\python.exe check_yolo.py) else (echo YOLO not installed)
if exist face_landmarker.task (echo Model twarzy: OK) else (echo Model twarzy: BRAK)
if exist models\age_net.caffemodel (echo Model wieku: OBECNY) else (echo Model wieku: NIEZAINSTALOWANY)
echo W aplikacji v4 nie ma klasyfikacji plci.
pause
