@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo [ERROR] Cannot access app folder. & pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (echo [ERROR] Run INSTALL_ONCE.bat first. & pause & popd & exit /b 1)
if "%~1"=="" (echo Drag PLY files or folders onto this BAT. & pause & popd & exit /b 2)
".venv\Scripts\python.exe" "batch_multiple_ply.py" --mode rebuild-8k %*
set "CODE=%ERRORLEVEL%"
pause
popd
exit /b %CODE%
