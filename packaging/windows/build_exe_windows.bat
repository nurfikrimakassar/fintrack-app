@echo off
setlocal enabledelayedexpansion

REM Resolve absolute paths
set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%\..\..") do set "PROJECT_DIR=%%~fI"
for %%I in ("%PROJECT_DIR%\..") do set "PARENT_DIR=%%~fI"
set "OUTPUT_DIR=%PARENT_DIR%\FinTrack_EXE_Output"
set "VENV_DIR=%OUTPUT_DIR%\venv"

echo.
echo [1/5] Project dir: %PROJECT_DIR%
echo [2/5] Output dir : %OUTPUT_DIR%
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

echo [3/5] Create venv...
python -m venv "%VENV_DIR%"
if errorlevel 1 goto :err

echo [4/5] Install dependencies...
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r "%PROJECT_DIR%\requirements.txt" pyinstaller
if errorlevel 1 goto :err

echo [5/5] Build FinTrack.exe...
pyinstaller --noconfirm --clean --onefile --windowed --name FinTrack ^
  --distpath "%OUTPUT_DIR%\dist" ^
  --workpath "%OUTPUT_DIR%\build" ^
  --specpath "%OUTPUT_DIR%\spec" ^
  --hidden-import=matplotlib.backends.backend_qtagg ^
  --hidden-import=PyQt6.sip ^
  --collect-data=matplotlib ^
  --collect-all=reportlab ^
  "%PROJECT_DIR%\main.py"
if errorlevel 1 goto :err

echo.
echo Build selesai.
echo EXE: %OUTPUT_DIR%\dist\FinTrack.exe
exit /b 0

:err
echo.
echo Build gagal. Cek log error di atas.
exit /b 1
