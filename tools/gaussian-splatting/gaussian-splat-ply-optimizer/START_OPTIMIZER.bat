@echo off
setlocal
title Gaussian Splat PLY Optimizer v1
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
 echo Nie znaleziono Pythona 3.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 echo [1/2] Instalacja srodowiska...
 %PY% -m venv .venv
 ".venv\Scripts\python.exe" -m pip install --upgrade pip --index-url https://pypi.org/simple
 ".venv\Scripts\python.exe" -m pip install numpy --index-url https://pypi.org/simple
)
echo [2/2] Start...
".venv\Scripts\python.exe" gaussian_splat_optimizer.py
