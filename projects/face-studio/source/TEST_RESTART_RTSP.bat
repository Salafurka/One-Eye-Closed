@echo off
cd /d "%~dp0"
title FaceTrack Studio v8.4 - Test STOP START RTSP
set "P=%~dp0.venv\Scripts\python.exe"
if not exist "%P%" (
 echo [BLAD] Brak .venv - uruchom INSTALL.bat.
 pause
 exit /b 1
)
"%P%" RTSP_TEST_RESTART_V84.py
if errorlevel 1 (
 echo [BLAD] Restart RTSP nie przeszedl testu. Skopiuj wynik tego okna.
) else (
 echo [OK] Strumien RTSP mozna pauzowac i wznowic bez zrywania polaczenia.
)
pause
