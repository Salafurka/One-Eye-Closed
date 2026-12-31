@echo off
cd /d "%~dp0"
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo No venv: using the system Python for this standalone UDP test.
  set "PYTHON=python"
)
"%PYTHON%" TEST_TEXT_OSC.py
pause
