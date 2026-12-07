@echo off
REM ============================================================
REM  CampusFind - Smart Campus Lost & Found Management System
REM  Double-click this file to install requirements and start
REM  the website at http://127.0.0.1:5000
REM ============================================================
title CampusFind Server
cd /d "%~dp0"

echo.
echo  ==========================================
echo   CampusFind - Lost ^& Found System (BUBT)
echo  ==========================================
echo.

REM 1. Check that Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3 from https://www.python.org/downloads/
    echo and tick "Add Python to PATH" during installation.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version') do echo [OK] %%v found

REM 2. Install the required packages
echo.
echo [1/2] Installing requirements from requirements.txt ...
python -m pip install -r requirements.txt --disable-pip-version-check
if errorlevel 1 (
    echo.
    echo [WARNING] Could not install requirements. If you are offline and
    echo Flask is already installed, the server may still start.
)

REM 3. Open the browser a few seconds after the server starts
echo.
echo [2/2] Starting the server ...
echo   Website : http://127.0.0.1:5000
echo   Admin   : admin@campusfind.test   / Admin123!
echo   Student : student@campusfind.test / Student123!
echo   Press CTRL+C in this window to stop the server.
echo.
start "" /b cmd /c "ping -n 4 127.0.0.1 >nul & start http://127.0.0.1:5000"

python app.py

echo.
echo Server stopped.
pause
