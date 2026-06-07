@echo off
setlocal enabledelayedexpansion
title FoodDash Backend Server
color 0A

echo.
echo  ==========================================
echo   FoodDash Backend API - Starting...
echo  ==========================================
echo.

:: ── Step 1: Navigate to backend folder ────────────────────────────────────────
:: %~dp0 is always the folder this .bat lives in (no matter which drive/path)
set "BACKEND_DIR=%~dp0backend"

cd /d "%BACKEND_DIR%"
if errorlevel 1 (
    color 0C
    echo  [ERROR] Cannot navigate to backend folder.
    echo  Expected path: %BACKEND_DIR%
    echo.
    pause
    exit /b 1
)

echo  [OK] Working directory: %CD%
echo.

:: ── Step 2: Confirm app.py exists ─────────────────────────────────────────────
if not exist "app.py" (
    color 0C
    echo  [ERROR] app.py not found in: %CD%
    echo  Make sure this .bat file is inside the FoodDash folder.
    echo.
    pause
    exit /b 1
)
echo  [OK] app.py found.

:: ── Step 3: Check Python ───────────────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo  [ERROR] Python is not installed or not in PATH.
    echo  Download: https://python.org/downloads
    echo  During install: check "Add Python to PATH"
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo  [OK] %%v found.

:: ── Step 4: Check / create .env ───────────────────────────────────────────────
if not exist ".env" (
    color 0E
    echo  [WARN] .env not found. Creating from .env.example...
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo  [WARN] .env created. Open it and set your MySQL password.
        echo.
        notepad ".env"
        echo  [INFO] Close this window and run START_BACKEND.bat again after editing .env.
        pause
        exit /b 0
    ) else (
        echo  [ERROR] .env.example also missing. Cannot create .env automatically.
        pause
        exit /b 1
    )
)
echo  [OK] .env file found.

:: ── Step 5: Install packages if Flask is missing ──────────────────────────────
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Flask not found. Installing packages from requirements.txt...
    pip install -r requirements.txt
    if errorlevel 1 (
        color 0C
        echo  [ERROR] pip install failed. Check your internet connection and try again.
        pause
        exit /b 1
    )
    echo  [OK] Packages installed successfully.
    echo.
) else (
    echo  [OK] All required packages are already installed.
)

:: ── Step 6: Check if port 5000 is already in use ──────────────────────────────
netstat -ano | findstr ":5000 " >nul 2>&1
if not errorlevel 1 (
    color 0E
    echo  [WARN] Port 5000 is already in use by another process.
    echo  The server may fail to start. If it does, close any other Flask
    echo  instances and run this script again.
    echo.
)

:: ── Step 7: Start Flask server ────────────────────────────────────────────────
color 0A
echo.
echo  ==========================================
echo   Server starting at:
echo   http://127.0.0.1:5000
echo.
echo   Press CTRL+C to stop the server.
echo  ==========================================
echo.

python app.py

:: ── If we get here, server stopped ────────────────────────────────────────────
echo.
echo  [INFO] Server has stopped.
echo.
if errorlevel 1 (
    color 0C
    echo  [ERROR] Server exited with an error (exit code: %errorlevel%).
    echo  Run START_BACKEND_DEBUG.bat for detailed output.
)
echo.
pause
