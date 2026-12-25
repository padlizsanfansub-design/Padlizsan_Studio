@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0venv\Scripts\python.exe"
set "APP_DIR=%~dp0Studio_APP\PadlizsanStudio"
set "APP_EXE=%APP_DIR%\PadlizsanStudio.exe"
set "MARKER=%APP_DIR%\.studio-app-ready"
echo ============================================
echo Padlizsan Studio v3.0 ALPHA 12 - EXE keszitese
echo ============================================
if exist "%PY%" goto checkdeps
where py >nul 2>nul
if not errorlevel 1 py -3.11 -m venv "%~dp0venv"
if not exist "%PY%" python -m venv "%~dp0venv"
if not exist "%PY%" goto fail
:checkdeps
"%PY%" -c "import PyInstaller, requests, PIL, tkinter; assert PyInstaller.__version__.split('.')[0] == '6'" >nul 2>nul
if not errorlevel 1 goto build
"%PY%" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto fail
:build
if exist "%MARKER%" del /q "%MARKER%"
if exist "%MARKER%" goto fail
if not exist "%~dp0build_studio" mkdir "%~dp0build_studio"
if not exist "%~dp0build_studio" goto fail
echo.
echo [1/3] Sajat ikonos, frissitheto EXE keszitese...
echo Ez az elso telepiteskor nehany percet is igenybe vehet.
"%PY%" "%~dp0studio_release_pack.py" version-file "%~dp0studio_version_info.txt"
if errorlevel 1 goto fail
"%PY%" -m PyInstaller --noconfirm --clean --onedir --windowed --noupx --name PadlizsanStudio --distpath "%~dp0Studio_APP" --workpath "%~dp0build_studio" --specpath "%~dp0build_studio" --paths "%~dp0." --icon "%~dp0PadlizsanStudio.ico" --version-file "%~dp0studio_version_info.txt" --add-data "%~dp0PadlizsanStudio.ico;." --add-data "%~dp0studio_apply_update.ps1;." "%~dp0studio_exe_entry.py"
if errorlevel 1 goto fail
if not exist "%APP_EXE%" goto fail
echo.
echo [2/3] Az elkeszult program inditasi ellenorzese (API-hivas nelkul)...
start "" /wait "%APP_EXE%" --studio-build-check
if errorlevel 1 goto fail
"%PY%" "%~dp0studio_release_pack.py" prepare "%APP_DIR%"
if errorlevel 1 goto fail
if not exist "%MARKER%" goto fail
echo.
echo [3/3] Asztali es Start menu parancsikon frissitese...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Create_Studio_Shortcut.ps1"
if errorlevel 1 goto shortcut_fail
echo.
echo KESZ: Az asztali Padlizsan Studio ikonrol inditsd!
echo A Studio_APP mappaban levo teljes alkalmazasra szukseg van.
if /I not "%~1"=="/silent" pause
exit /b 0
:shortcut_fail
echo [HIBA] Az EXE kesz, de a parancsikon nem jott letre.
echo Kattints a Studio_APP\PadlizsanStudio\PadlizsanStudio.exe fajlra,
echo vagy futtasd ujra a Parancsikon_keszito.bat fajlt.
if /I not "%~1"=="/silent" pause
exit /b 1
:fail
echo.
echo [HIBA] Az EXE keszitese vagy inditasi tesztje sikertelen.
echo Ellenorizd a fenti hibauzenetet es a Python telepitest.
if exist "%APP_DIR%\studio_build_error.txt" type "%APP_DIR%\studio_build_error.txt"
if /I not "%~1"=="/silent" pause
exit /b 1
