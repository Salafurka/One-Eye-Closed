@echo off
setlocal
cd /d "%~dp0"
title FaceTrack Studio v8 - DIAGNOZA TTS
if not exist ".venv\Scripts\python.exe" (
 echo [BLAD] Najpierw uruchom INSTALL.bat
 pause
 exit /b 1
)
".venv\Scripts\python.exe" tts_diagnostics.py
pause
