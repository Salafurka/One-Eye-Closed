@echo off
setlocal
cd /d "%~dp0"
set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not exist "%UV%" set "UV=uv"
echo [1/2] Creating isolated Python 3.13 environment...
"%UV%" venv --python 3.13 .venv
if errorlevel 1 (
  echo ERROR: Cannot create Python environment. Check uv installation.
  pause & exit /b 1
)
echo [2/2] Installing reconstruction and UV libraries...
"%UV%" pip install --python ".venv\Scripts\python.exe" "numpy<3" scipy "open3d>=0.20.0" trimesh pillow "xatlas>=0.0.11"
if errorlevel 1 (
  echo ERROR: Python dependencies failed to install.
  pause & exit /b 1
)
echo SUCCESS. Drag standard 3DGS PLY onto RUN_PREVIEW.bat
pause
