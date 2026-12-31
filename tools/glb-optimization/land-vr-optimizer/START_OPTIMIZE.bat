@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title LAND VR OPTIMIZER v7 - FAST BAKE

echo ================================================================
echo LAND VR OPTIMIZER v7 - FAST BAKE / NO DECIMATE
echo Voxel Remesh + Smooth + Planar Cleanup + UV Transfer
echo ================================================================
echo.
set "BLENDER=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo ERROR: Nie znaleziono Blender 4.5:
  echo %BLENDER%
  pause
  exit /b 1
)
if not exist INPUT mkdir INPUT
if not exist OUTPUT mkdir OUTPUT

echo Wrzuć Land_1.glb ... Land_7.glb do folderu INPUT.
echo.
echo Jakosc RETOPOLOGII ^(bez Decimate^):
echo 1 = HIGH       - najwiecej detalu, ok. do PCVR
echo 2 = BALANCED   - zalecane VR
echo 3 = AGGRESSIVE - mocniejsza optymalizacja
echo 4 = ULTRA VR   - najmniej geometrii / najgladsze shape
set /p Q=Wybierz [2]: 
if "%Q%"=="" set Q=2
if "%Q%"=="1" set DENSITY=high
if "%Q%"=="2" set DENSITY=balanced
if "%Q%"=="3" set DENSITY=aggressive
if "%Q%"=="4" set DENSITY=ultra
if not defined DENSITY set DENSITY=balanced

echo.
echo Rozdzielczosc jednego atlasu BaseColor na Land:
echo 1 = 2048
echo 2 = 4096 [zalecane]
echo 3 = 8192 [maksymalna jakosc / duzo RAM]
set /p S=Wybierz [2]: 
if "%S%"=="" set S=2
if "%S%"=="1" set SIZE=2048
if "%S%"=="2" set SIZE=4096
if "%S%"=="3" set SIZE=8192
if not defined SIZE set SIZE=4096

echo.
echo Start: density=%DENSITY% atlas=%SIZE%
"%BLENDER%" -b --factory-startup --python "%~dp0land_vr_optimizer.py" -- --input "%~dp0INPUT" --output "%~dp0OUTPUT" --density %DENSITY% --size %SIZE%
set ERR=%ERRORLEVEL%
echo.
if not "%ERR%"=="0" echo BLAD. Sprawdz OUTPUT\optimizer.log
if "%ERR%"=="0" echo GOTOWE. Wyniki sa w OUTPUT.
pause
exit /b %ERR%
