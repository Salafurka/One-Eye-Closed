@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo Error. & pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (echo Run INSTALL_ONCE.bat first. & pause & popd & exit /b 1)
if "%~1"=="" (echo Drag one or more PLY files here. & pause & popd & exit /b 2)
".venv\Scripts\python.exe" "batch_flexible.py" --profile standard --reduce-percent 60 --texture 8192 --tiles 1 %*
set "CODE=%ERRORLEVEL%"
pause
popd
exit /b %CODE%
