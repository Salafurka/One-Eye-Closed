@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Missing .venv - run INSTALL_ONCE.bat, or copy these v2 files into your existing v1 folder.
 pause & exit /b 1
)
if "%~1"=="" (
 echo Drag and drop ORIGINAL Gaussian PLY onto this BAT.
 echo It will automatically find OLD GLB in: ^<PLYname^>_LOWPOLY\^<PLYname^>_LOWPOLY_TEXTURED.glb
 pause & exit /b 1
)
echo Baking 8192x8192 texture to PREVIOUS GLB geometry. Geometry WILL NOT be reconstructed.
".venv\Scripts\python.exe" "splat_to_mesh_hq.py" "%~f1" --reuse-existing --color-points 1600000 --texture 8192 --tiles 1 --color-neighbors 3 --sharpness 4.0
if errorlevel 1 (echo ERROR - please send the last lines from this window.) else (echo SUCCESS. Check folder ^<PLYname^>_SPLAT2MESH_HQ beside source PLY.)
pause
