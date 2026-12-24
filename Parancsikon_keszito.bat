@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0Studio_APP\PadlizsanStudio\PadlizsanStudio.exe" goto build
if not exist "%~dp0Studio_APP\PadlizsanStudio\.studio-app-ready" goto build
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Create_Studio_Shortcut.ps1"
set "RESULT=%errorlevel%"
goto finish
:build
call "%~dp0Build_EXE_Windows.bat" /silent
set "RESULT=%errorlevel%"
:finish
if not "%RESULT%"=="0" echo [HIBA] A parancsikon nem keszult el. Ellenorizd a telepitest.
if /I not "%~1"=="/silent" pause
exit /b %RESULT%
