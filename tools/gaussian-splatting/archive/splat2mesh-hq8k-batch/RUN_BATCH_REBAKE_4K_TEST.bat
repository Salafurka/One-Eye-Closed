@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo [ERROR] App folder inaccessible. & pause & exit /b 1)
title Splat2Mesh HQ8K - Multiple PLY 4K Test
if not exist ".venv\Scripts\python.exe" (echo [ERROR] Run INSTALL_ONCE.bat first. & pause & popd & exit /b 1)
if "%~1"=="" (echo Drag one or MANY original PLY files with existing v1 GLBs. & pause & popd & exit /b 2)
".venv\Scripts\python.exe" "batch_multiple_ply.py" --mode rebake-4k-test %*
set "CODE=%ERRORLEVEL%"
echo Logs in BATCH_REPORTS.
pause
popd
exit /b %CODE%
