@echo off
setlocal enabledelayedexpansion
title FoodDash Backend - DEBUG MODE
color 0B

echo.
echo  ==========================================
echo   FoodDash Backend - DEBUG MODE
echo   Every step is logged below.
echo  ==========================================
echo.

:: ── Environment Info ──────────────────────────────────────────────────────────
echo  [DEBUG] Timestamp: %DATE% %TIME%
echo  [DEBUG] This script location: %~dp0
echo  [DEBUG] Backend target: %~dp0backend
echo.

:: ── Step 1: Navigate to backend ───────────────────────────────────────────────
echo  [STEP 1] Navigating to backend folder...
set "BACKEND_DIR=%~dp0backend"
cd /d "%BACKEND_DIR%"
if errorlevel 1 (
    echo  [FAIL] Cannot cd into: %BACKEND_DIR%
    echo  Check that the folder exists.
    pause
    exit /b 1
)
echo  [OK]   Current directory: %CD%
echo.

:: ── Step 2: List backend files ────────────────────────────────────────────────
echo  [STEP 2] Files in backend folder:
dir /b
echo.

:: ── Step 3: Check app.py ──────────────────────────────────────────────────────
echo  [STEP 3] Checking for app.py...
if not exist "app.py" (
    echo  [FAIL] app.py not found!
    pause
    exit /b 1
)
echo  [OK]   app.py exists.
echo.

:: ── Step 4: Python version ────────────────────────────────────────────────────
echo  [STEP 4] Checking Python...
python --version
if errorlevel 1 (
    echo  [FAIL] Python not found in PATH.
    echo  Install from https://python.org and check "Add to PATH".
    pause
    exit /b 1
)
echo  [OK]   Python found.
echo.

:: ── Step 5: pip version ───────────────────────────────────────────────────────
echo  [STEP 5] Checking pip...
pip --version
if errorlevel 1 (
    echo  [WARN] pip not found or not working.
)
echo.

:: ── Step 6: Check .env ────────────────────────────────────────────────────────
echo  [STEP 6] Checking .env file...
if not exist ".env" (
    echo  [WARN] .env not found.
    if exist ".env.example" (
        echo  [INFO] Copying .env.example to .env...
        copy ".env.example" ".env" >nul
        echo  [WARN] .env created. Set DB_PASSWORD before starting server.
        echo  Opening .env in Notepad...
        notepad ".env"
        echo.
        echo  Re-run this script after saving .env.
        pause
        exit /b 0
    ) else (
        echo  [FAIL] .env.example also missing.
        pause
        exit /b 1
    )
)
echo  [OK]   .env exists.
echo  [INFO] .env keys (values hidden):
for /f "tokens=1 delims==" %%k in (.env) do echo          %%k=***
echo.

:: ── Step 7: Verify each package ───────────────────────────────────────────────
echo  [STEP 7] Verifying Python packages...

python -c "import flask; print('  flask         OK -', flask.__version__)"        2>&1
python -c "import flask_cors; print('  flask_cors    OK')"                         2>&1
python -c "import mysql.connector; print('  mysql-connector OK')"                  2>&1
python -c "import dotenv; print('  python-dotenv OK')"                            2>&1
python -c "import bcrypt; print('  bcrypt        OK')"                            2>&1

:: Install missing packages
python -c "import flask; import flask_cors; import mysql.connector; import dotenv; import bcrypt" >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [INFO] One or more packages missing. Installing requirements.txt...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo  [FAIL] pip install failed. Check internet or pip setup.
        pause
        exit /b 1
    )
    echo  [OK]   Packages installed.
)
echo.

:: ── Step 8: Port 5000 check ───────────────────────────────────────────────────
echo  [STEP 8] Checking if port 5000 is available...
netstat -ano | findstr ":5000 " >nul 2>&1
if not errorlevel 1 (
    echo  [WARN] Port 5000 is ALREADY IN USE. Details:
    netstat -ano | findstr ":5000 "
    echo.
    echo  To fix: open Task Manager, find the process using port 5000, and end it.
    echo  Or change PORT= in .env to a different number (e.g. 5001).
    echo.
) else (
    echo  [OK]   Port 5000 is free.
)
echo.

:: ── Step 9: Test DB import ────────────────────────────────────────────────────
echo  [STEP 9] Testing database config import...
python -c "from config.db import get_connection; print('  config.db import OK')" 2>&1
echo.

:: ── Step 10: Start Flask ──────────────────────────────────────────────────────
echo  [STEP 10] Starting Flask server...
echo  ==========================================
echo   http://127.0.0.1:5000
echo   Press CTRL+C to stop.
echo  ==========================================
echo.

set FLASK_DEBUG=1
python app.py

echo.
echo  ==========================================
echo  [INFO] Server stopped (exit code: %errorlevel%)
echo  ==========================================
echo.
pause
