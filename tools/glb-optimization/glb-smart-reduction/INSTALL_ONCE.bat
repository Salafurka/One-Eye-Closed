@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
set "UVEXE=%USERPROFILE%\.local\bin\uv.exe"
if exist "%UVEXE%" (
 "%UVEXE%" venv --python 3.13 ".venv"
 if errorlevel 1 goto :BAD
 "%UVEXE%" pip install --python ".venv\Scripts\python.exe" "Pillow>=11,<14" "numpy>=2,<3" "scipy>=1.15,<2"
 if errorlevel 1 goto :BAD
) else (
 py -3 -m venv .venv
 if errorlevel 1 goto :BAD
 ".venv\Scripts\python.exe" -m pip install "Pillow>=11,<14" "numpy>=2,<3" "scipy>=1.15,<2"
 if errorlevel 1 goto :BAD
)
".venv\Scripts\python.exe" "app.py" --install-engine
if errorlevel 1 goto :BAD
echo.
echo Gotowe. Przeciagnij GLB na 01_SMART_2K.bat
pause
exit /b 0
:BAD
echo.
echo [BLAD] Instalacja nieudana. Sprawdz komunikaty powyzej.
pause
exit /b 1
