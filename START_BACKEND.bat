@echo off
title FoodDash Backend Server
color 0A

echo.
echo  ==========================================
echo   FoodDash Backend API - Starting...
echo  ==========================================
echo.

:: Change to the backend directory
cd /d "%~dp0backend"

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo  [ERROR] Python is not installed or not on PATH.
    echo  Please install Python from https://python.org
    pause
    exit
)

:: Check if Flask is installed, if not install it
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Installing required packages...
    pip install -r requirements.txt
    echo.
)

echo  [OK] Python found
echo  [OK] Starting Flask server...
echo.
echo  ==========================================
echo   Server running at:
echo   http://127.0.0.1:5000
echo.
echo   Press CTRL+C to stop the server
echo  ==========================================
echo.

:: Start the Flask app
python app.py

:: If server stops, pause so window stays open
echo.
echo  [INFO] Server stopped.
pause
