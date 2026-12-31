@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || (echo [ERROR] Nie mozna wejsc do folderu aplikacji. & pause & exit /b 1)
title Splat2Mesh HQ8K - Installation
set "UV_BIN=%USERPROFILE%\.local\bin\uv.exe"
if not exist "%UV_BIN%" (
  where uv >nul 2>&1
  if errorlevel 1 (
    echo [ERROR] Program uv nie jest zainstalowany lub nie ma go w PATH.
    echo Najpierw zainstaluj uv: https://docs.astral.sh/uv/getting-started/installation/
    echo Potem ponownie uruchom INSTALL_ONCE.bat.
    pause
    popd
    exit /b 1
  )
  set "UV_BIN=uv"
)
echo [1/2] Creating isolated Python 3.13 environment...
"%UV_BIN%" venv --python 3.13 .venv
if errorlevel 1 (
  echo [ERROR] Cannot create Python environment. Check uv installation.
  pause
  popd
  exit /b 1
)
echo [2/2] Installing reconstruction and UV dependencies...
"%UV_BIN%" pip install --python ".venv\Scripts\python.exe" -r "requirements.txt"
if errorlevel 1 (
  echo [ERROR] Failed to install dependencies. Check network connection.
  pause
  popd
  exit /b 1
)
echo.
echo SUCCESS! Drag multiple .ply files onto RUN_BATCH_REBUILD_8K.bat.
pause
popd
