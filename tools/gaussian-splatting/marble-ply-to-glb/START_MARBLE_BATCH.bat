@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Marble ZIP + PLY to GLB Batch v5 - Open3D 0.20 FIX

set "PIP_CONFIG_FILE=NUL"
set "PIP_INDEX_URL=https://pypi.org/simple"
set "PIP_EXTRA_INDEX_URL="
set "PIP_DISABLE_PIP_VERSION_CHECK=1"

if not exist "INPUT" mkdir "INPUT"
if not exist "OUTPUT" mkdir "OUTPUT"

if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import open3d, numpy, scipy, plyfile, xatlas, PIL, numba" >nul 2>&1
  if not errorlevel 1 goto run
  echo Poprzednie srodowisko jest niekompletne - usuwam .venv...
  rmdir /s /q ".venv"
)

echo [1/3] Szukam zgodnego Pythona...
py -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  echo Uzywam Python 3.13.
  py -3.13 -m venv .venv || goto :err
  goto install
)
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  echo Uzywam Python 3.12.
  py -3.12 -m venv .venv || goto :err
  goto install
)
py -3.11 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  echo Uzywam Python 3.11.
  py -3.11 -m venv .venv || goto :err
  goto install
)

echo.
echo Nie znaleziono Python 3.11-3.13 x64.
echo Zainstaluj Python 3.13 x64 lub 3.12 x64 z python.org.
pause
exit /b 1

:install
echo [2/3] Instaluje zaleznosci z oficjalnego PyPI...
".venv\Scripts\python.exe" -m pip install --isolated --index-url https://pypi.org/simple --upgrade pip setuptools wheel || goto :err
".venv\Scripts\python.exe" -m pip install --isolated --index-url https://pypi.org/simple -r requirements.txt || goto :err
".venv\Scripts\python.exe" -c "import open3d, numpy, scipy, plyfile, xatlas, PIL, numba; print('Open3D', open3d.__version__)" || goto :err

type nul > ".venv\installed.ok"

:run
echo [3/3] Uruchamiam Marble Batch v5...
echo.
echo Wrzuc pliki do folderu INPUT jako np.:
echo   Land_1.zip
echo   Land_1.ply
echo   Land_2.zip
echo   Land_2.ply
echo.
".venv\Scripts\python.exe" marble_batch.py
if errorlevel 1 goto :err_run

echo.
echo KONIEC. Wyniki sa w folderze OUTPUT.
pause
exit /b 0

:err
echo.
echo BLAD instalacji.
echo Jesli blad dotyczy sieci, sprawdz czy https://pypi.org dziala w przegladarce.
pause
exit /b 1

:err_run
echo.
echo BLAD uruchomienia. Szczegoly sa powyzej i w OUTPUT\...\conversion.log
pause
exit /b 1
