@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
if "%~1"=="" (
 echo Przeciagnij jeden lub wiele GLB albo folder na plik BAT.
 pause
 exit /b 2
)
if not exist ".venv\Scripts\python.exe" (
 echo [BLAD] Brak srodowiska Python, uruchom INSTALL_ONCE.bat.
 pause
 exit /b 2
)
if not exist "tools\gltfpack.exe" (
 echo [BLAD] Brak gltfpack.exe, uruchom INSTALL_ONCE.bat.
 pause
 exit /b 2
)
echo ==========================================================
echo SMART REAL REDUCTION v6 - %STYLE% - TEXTURES %TEX% px
echo ==========================================================
".venv\Scripts\python.exe" "app.py" --texture-size %TEX% --style %STYLE% %*
set "CODE=%ERRORLEVEL%"
echo.
echo FINISHED. Exit code: %CODE%
pause
exit /b %CODE%
