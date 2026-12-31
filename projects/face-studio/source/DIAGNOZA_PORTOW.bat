@echo off
setlocal
cd /d "%~dp0"
title FaceTrack - diagnoza portow v8.5
chcp 65001 >nul
 echo === Porty FaceTrack (tylko lokalne informacje) ===
 echo 8554: audio RTSP
 echo 8555: video RTSP
 echo 8655: test video
 echo 8892: domyslny MoQ - w v8.5 jest wylaczony
 echo.
 for %%P in (8554 8555 8655 8892) do (
   echo --- Port %%P ---
   netstat -ano -p tcp | findstr /C:":%%P "
 )
 echo.
 echo Jesli widzisz LISTENING na 8555 przy wylaczonym FaceTrack,
 echo znajdz odpowiadajacy PID w ostatniej kolumnie i sprawdz go:
 echo     tasklist /FI "PID eq NUMER_PID"
 echo Nie koncz procesow bez potwierdzenia, do jakiego programu naleza.
 echo.
 pause
