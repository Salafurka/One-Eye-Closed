@echo off
setlocal
cd /d "%~dp0"
set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not exist "%UV%" set "UV=uv"
echo Creating separate environment for CLEAN SHARP (no Blender required)...
"%UV%" venv --python 3.13 .venv
if errorlevel 1 (echo ERROR creating environment. Check uv. & pause & exit /b 1)
"%UV%" pip install --python ".venv\Scripts\python.exe" numpy pillow opencv-python-headless
if errorlevel 1 (echo ERROR installing packages. & pause & exit /b 1)
echo Ready. Drag an existing GLB onto RUN_CLEAN_NATURAL.bat
pause
