@echo off
setlocal
cd /d "%~dp0"
echo Padlizsan Studio telepito - v3.0 ALPHA 11
if not exist "%~dp0Studio_APP\PadlizsanStudio\PadlizsanStudio.exe" goto setup
if not exist "%~dp0Studio_APP\PadlizsanStudio\.studio-app-ready" goto setup
if not exist "%~dp0Studio_APP\PadlizsanStudio\studio_release.json" goto setup
call "%~dp0Parancsikon_keszito.bat" /silent
if errorlevel 1 goto fail
goto ready
:setup
if not exist "%~dp0venv\Scripts\python.exe" (
  where py >nul 2>nul
  if not errorlevel 1 py -3.11 -m venv "%~dp0venv"
  if not exist "%~dp0venv\Scripts\python.exe" python -m venv "%~dp0venv"
)
if not exist "%~dp0venv\Scripts\python.exe" goto fail
"%~dp0venv\Scripts\python.exe" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto fail
call "%~dp0Build_EXE_Windows.bat" /silent
if errorlevel 1 goto fail
:ready
echo.
echo Kesz. Inditas: az asztali Padlizsan Studio ikon.
echo Nem kell a CMD-t vagy a Python fajlt megnyitni.
pause
exit /b 0
:fail
echo.
echo [HIBA] A telepites nem sikerult. Ellenorizd a fenti hibauzenetet.
pause
exit /b 1
