@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run INSTALL_ONCE.bat first!
 pause & exit /b 1
)
if "%~1"=="" (
 echo Drag your EXISTING textured GLB from Splat2Mesh v2 onto this file.
 echo You can also drag an 8K PNG image.
 pause & exit /b 1
)
".venv\Scripts\python.exe" "clean_sharp_glb.py" "%~f1" --mode natural
if errorlevel 1 (echo ERROR - copy the log from above.) else (echo SUCCESS - see _CLEAN_SHARP output folder next to your GLB.)
pause
