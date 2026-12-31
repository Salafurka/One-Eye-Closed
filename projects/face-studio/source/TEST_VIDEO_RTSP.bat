@echo off
cd /d "%~dp0"
title FaceTrack Studio v8.3 - RTSP Test (camera not required)
set "P=%~dp0.venv\Scripts\python.exe"
if not exist "%P%" (
 echo [BLAD] Nie znaleziono .venv. Uruchom INSTALL.bat
 pause
 exit /b 1
)
"%P%" RTSP_TEST_SYNTHETIC.py
if errorlevel 1 (
 echo [BLAD] RTSP video nie przeszedl testu. Skopiuj logi z powyzszego okna.
) else (
 echo [OK] RTSP video dziala. Uzyj 127.0.0.1:8555 w TouchDesignerze.
)
pause
