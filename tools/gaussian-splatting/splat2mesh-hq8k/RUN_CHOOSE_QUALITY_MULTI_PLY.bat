@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo [ERROR] App folder not available. & pause & exit /b 1)
title Splat2Mesh HQ8K - Select Detail and LowPoly Reduction
if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] First run INSTALL_ONCE.bat
  pause
  popd
  exit /b 1
)
if "%~1"=="" (
  echo Drag one or more original Gaussian .PLY files - or an entire folder - onto this BAT.
  pause
  popd
  exit /b 2
)
".venv\Scripts\python.exe" "batch_flexible.py" %*
set "CODE=%ERRORLEVEL%"
echo.
echo End of run. Check BATCH_REPORTS for full results.
pause
popd
exit /b %CODE%
