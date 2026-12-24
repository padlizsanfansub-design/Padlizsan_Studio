@echo off
setlocal
cd /d "%~dp0"
set "APP_DIR=%~dp0Studio_APP\PadlizsanStudio"
if not exist "%APP_DIR%\PadlizsanStudio.exe" goto setup
if not exist "%APP_DIR%\.studio-app-ready" goto setup
goto launch
:setup
call "%~dp0install.bat"
if errorlevel 1 exit /b 1
:launch
if not exist "%APP_DIR%\PadlizsanStudio.exe" exit /b 1
if not exist "%APP_DIR%\.studio-app-ready" exit /b 1
start "" "%APP_DIR%\PadlizsanStudio.exe"
exit /b %errorlevel%
