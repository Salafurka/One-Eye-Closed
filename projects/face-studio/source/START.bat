@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title FaceTrack Studio v9.1.2 - by Salafurka
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [BLAD] Brak .venv. Uruchom INSTALL.bat.
  pause
  exit /b 1
)
"%PYTHON%" -c "import main; print('Core imports OK')"
if errorlevel 1 (
  echo [BLAD] Brak bibliotek. Uruchom INSTALL.bat.
  pause
  exit /b 1
)
"%PYTHON%" main.py
if errorlevel 1 (
  echo.
  echo [BLAD] Aplikacja przerwala dzialanie. Skopiuj komunikat.
  pause
  exit /b 1
)
exit /b 0
