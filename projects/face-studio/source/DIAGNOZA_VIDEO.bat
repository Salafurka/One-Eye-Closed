@echo off
cd /d "%~dp0"
setlocal
title FaceTrack Studio - Video RTSP Diagnostics
echo FaceTrack video logs:
if exist rtsp_runtime\logs\mediamtx_video.log type rtsp_runtime\logs\mediamtx_video.log
if exist rtsp_runtime\logs\ffmpeg_video.log type rtsp_runtime\logs\ffmpeg_video.log
echo.
echo Checking server on localhost TCP 8555:
powershell -NoProfile -Command "Test-NetConnection 127.0.0.1 -Port 8555"
echo.
if exist rtsp_runtime\mediamtx.exe (echo [OK] MediaMTX installed) else (echo [BLAD] MediaMTX missing: INSTALL_RTSP.bat)
pause
