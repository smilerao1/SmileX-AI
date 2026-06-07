@echo off
title SmileX Builder
color 0B
echo.
echo  ============================================
echo   SMILEX AI - BUILD SYSTEM
echo  ============================================
echo.

py -3.11 --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.11 not found!
    pause & exit
)

echo [1/4] Installing PyInstaller...
py -3.11 -m pip install pyinstaller --quiet

echo.
echo [2/4] Building SmileX.exe...
py -3.11 -m PyInstaller ^
    --onefile ^
    --noconsole ^
    --name "SmileX" ^
    --icon "smilex_icon.ico" ^
    --add-data "smilex_ui.html;." ^
    --add-data "smilex_setup.html;." ^
    --hidden-import "flask" ^
    --hidden-import "flask_cors" ^
    --hidden-import "groq" ^
    --hidden-import "pyautogui" ^
    --hidden-import "webview" ^
    --hidden-import "webview.platforms.winforms" ^
    --collect-all "webview" ^
    smilex_app.py

if errorlevel 1 (
    echo [ERROR] Build failed!
    pause & exit
)

echo.
echo [3/4] Copying files to dist...
copy "smilex_ui.html" "dist\smilex_ui.html" >nul
copy "smilex_setup.html" "dist\smilex_setup.html" >nul
copy "smilex_icon.ico" "dist\smilex_icon.ico" >nul

echo.
echo [4/4] Building installer...
where makensis >nul 2>&1
if errorlevel 1 (
    "C:\Program Files (x86)\NSIS\makensis.exe" smilex_installer.nsi 2>nul
    "C:\Program Files\NSIS\makensis.exe" smilex_installer.nsi 2>nul
) else (
    makensis smilex_installer.nsi
)

echo.
echo  ============================================
echo   DONE! 
echo   SmileX_Setup.exe is ready to share!
echo  ============================================
echo.
pause
