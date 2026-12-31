@echo off
setlocal EnableExtensions
cd /d "%~dp0"
if not exist "%~dp0main.py" (
 echo Extract this patch next to START.bat and main.py, not in a subfolder.
 pause
 exit /b 1
)
call "%~dp0INSTALL.bat"
exit /b %ERRORLEVEL%
