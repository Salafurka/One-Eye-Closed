@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title FaceTrack Studio v9.1.2 - by Salafurka
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_windows.ps1" -Mode YoloCPU
set "RESULT=%ERRORLEVEL%"
if "%RESULT%"=="0" echo [OK] Installation successful.
if "%RESULT%"=="3" echo [WARN] Core OK, YOLO not installed. See install.log.
if not "%RESULT%"=="0" if not "%RESULT%"=="3" echo [ERROR] See install.log.
pause
exit /b %RESULT%
