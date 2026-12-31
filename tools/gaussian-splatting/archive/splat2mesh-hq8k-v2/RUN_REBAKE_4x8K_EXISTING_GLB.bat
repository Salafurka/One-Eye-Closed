@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Missing .venv - run INSTALL_ONCE.bat, or copy these v2 files into existing v1 folder.
 pause & exit /b 1
)
if "%~1"=="" (
 echo Drag ORIGINAL Gaussian PLY onto this BAT. Needs the old v1 GLB next to PLY.
 pause & exit /b 1
)
echo WARNING: ULTRA mode -- 4 separate 8192x8192 atlases, significantly more RAM/disk/VRAM.
echo Your original GLB geometry will be preserved but will be split into 4 spatial meshes.
".venv\Scripts\python.exe" "splat_to_mesh_hq.py" "%~f1" --reuse-existing --color-points 2400000 --texture 8192 --tiles 2 --color-neighbors 3 --sharpness 4.0
if errorlevel 1 (echo ERROR - please send the last lines from this window.) else (echo SUCCESS. Output beside source PLY in ^<PLYname^>_SPLAT2MESH_HQ.)
pause
