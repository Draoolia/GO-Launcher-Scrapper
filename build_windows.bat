@echo off
chcp 65001 >nul
echo ========================================
echo  GOLauncher Source Studio - Build EXE
echo ========================================
echo.
where python >nul 2>&1
if errorlevel 1 (
  echo [ERREUR] Python introuvable.
  pause
  exit /b 1
)
echo [1/3] Dependances...
python -m pip install --upgrade pip pyinstaller requests beautifulsoup4 lxml
echo.
echo [2/3] Compilation...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name GOLauncherSourceStudio GOLauncherSourceStudio.py
if errorlevel 1 (
  echo [ERREUR] Build echoue.
  pause
  exit /b 1
)
echo.
echo [3/3] OK : dist\GOLauncherSourceStudio.exe
echo ========================================
pause
