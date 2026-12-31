@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title FaceTrack Studio v4 - Wiek (opcjonalny)
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [BLAD] Uruchom INSTALL.bat
  pause
  exit /b 1
)
"%PYTHON%" download_age_models.py
if errorlevel 1 (
  echo [BLAD] Nie pobrano wszystkich modeli. Sprawdz komunikaty.
  pause
  exit /b 1
)
pause
exit /b 0
