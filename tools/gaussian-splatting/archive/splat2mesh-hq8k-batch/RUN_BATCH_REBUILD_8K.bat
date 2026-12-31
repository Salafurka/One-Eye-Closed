@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo [ERROR] App folder inaccessible. & pause & exit /b 1)
title Splat2Mesh HQ8K - Multiple PLY Rebuild
if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Run INSTALL_ONCE.bat first.
  pause
  popd
  exit /b 1
)
if "%~1"=="" (
  echo Drag one or MANY original Gaussian PLY files onto this BAT.
  echo Each one will be converted to its own GLB + 8K texture.
  pause
  popd
  exit /b 2
)
".venv\Scripts\python.exe" "batch_multiple_ply.py" --mode rebuild-8k %*
set "CODE=%ERRORLEVEL%"
echo.
echo Outputs are next to each original PLY, in its _SPLAT2MESH_HQ folder.
echo Logs are saved in BATCH_REPORTS here.
pause
popd
exit /b %CODE%
