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
echo Reconstructing new mesh + 8K color texture. To keep existing geometry, use RUN_REBAKE_8K_EXISTING_GLB.bat
".venv\Scripts\python.exe" "splat_to_mesh_hq.py" "%~f1" --geometry-points 320000 --target-faces 220000 --depth 9 --color-points 1600000 --texture 8192 --tiles 1 --opacity-min 0.10
if errorlevel 1 (echo ERROR - please send the last lines from this window.) else (echo SUCCESS. Output beside source PLY.)
pause
