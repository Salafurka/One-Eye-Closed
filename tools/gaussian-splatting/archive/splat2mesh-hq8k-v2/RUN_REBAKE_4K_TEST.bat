@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Missing .venv - run INSTALL_ONCE.bat, or copy these v2 files into existing v1 folder.
 pause & exit /b 1
)
if "%~1"=="" (
 echo Drag ORIGINAL Gaussian PLY onto this BAT.
 pause & exit /b 1
)
echo Lightweight COLOR-ONLY test, keeping exact same GLB geometry.
".venv\Scripts\python.exe" "splat_to_mesh_hq.py" "%~f1" --reuse-existing --color-points 500000 --texture 4096 --tiles 1
if errorlevel 1 (echo ERROR - please send the last lines from this window.) else (echo SUCCESS. Output beside source PLY in ^<PLYname^>_SPLAT2MESH_HQ.)
pause
