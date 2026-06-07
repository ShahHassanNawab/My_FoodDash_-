@echo off
title FoodDash Frontend
color 0B

echo.
echo  ==========================================
echo   FoodDash Frontend - Opening...
echo  ==========================================
echo.

:: Use relative path — works on ANY laptop
set "FRONTEND=%~dp0frontend\index.html"

if not exist "%FRONTEND%" (
    color 0C
    echo  [ERROR] frontend\index.html not found.
    echo  Make sure you run this .bat from the FoodDash folder.
    pause
    exit /b 1
)

echo  [OK] Found frontend\index.html
echo  [OK] Opening in your default browser...
echo.
echo  ==========================================
echo   TIP: Also run START_BACKEND.bat for
echo   full database functionality.
echo.
echo   Without backend: demo mode is active
echo   (all UI works, data is not saved to DB)
echo  ==========================================
echo.

start "" "%FRONTEND%"

echo  [OK] Browser launched.
echo.
pause
