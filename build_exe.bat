@echo off
setlocal
cd /d "%~dp0"
echo [1/2] Installing PyInstaller if needed...
python -m pip install pyinstaller --disable-pip-version-check
if errorlevel 1 goto :error
echo [2/2] Building one-file Windows executable...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "气象信息判别器" ^
  --paths "%~dp0backend" ^
  --add-data "%~dp0web;web" ^
  --add-data "%~dp0backend\ocr_windows.ps1;backend" ^
  --add-data "%~dp0backend\ocr_windows.ps1;." ^
  "%~dp0launcher.py"
if errorlevel 1 goto :error
echo.
echo Build complete:
echo   %~dp0dist\气象信息判别器.exe
pause
exit /b 0

:error
echo.
echo Build failed. Check the messages above.
pause
exit /b 1
