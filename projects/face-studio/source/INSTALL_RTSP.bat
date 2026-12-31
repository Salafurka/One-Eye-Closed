@echo off
setlocal
cd /d "%~dp0"
title FaceTrack Studio v8 - RTSP live installer
set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if not exist "%VENV_PY%" (
 echo [BLAD] Najpierw uruchom INSTALL.bat
 pause
 exit /b 1
)
"%VENV_PY%" -m pip install "imageio-ffmpeg==0.6.0"
if errorlevel 1 goto fail
"%VENV_PY%" install_rtsp_runtime.py
if errorlevel 1 goto fail
echo [OK] RTSP LIVE zainstalowane. Uruchom START.bat.
pause
exit /b 0
:fail
echo [BLAD] Instalacja RTSP nieudana; sprawdz komunikat powyzej.
pause
exit /b 1
