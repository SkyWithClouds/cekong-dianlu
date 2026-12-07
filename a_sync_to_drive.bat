@echo off
setlocal
chcp 65001 >nul

set "SCRIPT_DIR=%~dp0"
set "PYTHON=D:\Python312\python.exe"

if not exist "%PYTHON%" (
    set "PYTHON=python"
)

"%PYTHON%" "%SCRIPT_DIR%sync_drive.py" %*
set "RC=%ERRORLEVEL%"

echo.
pause
exit /b %RC%
