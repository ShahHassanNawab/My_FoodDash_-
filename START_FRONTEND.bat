@echo off
title FoodDash Frontend
color 0B

echo.
echo  ==========================================
echo   FoodDash Frontend - Opening...
echo  ==========================================
echo.

:: Path to the frontend index.html
set FRONTEND="%~dp0Frontend\fooddash-frontend\index.html"

:: Check if the file exists
if not exist %FRONTEND% (
    color 0C
    echo  [ERROR] Frontend\fooddash-frontend\index.html not found.
    echo  Make sure you are running this from the FoodDash folder.
    pause
    exit
)

echo  [OK] Found Frontend\fooddash-frontend\index.html
echo  [OK] Opening in your default browser...
echo.
echo  ==========================================
echo   Frontend is open in your browser.
echo.
echo   Make sure START_BACKEND.bat is also
echo   running for full functionality.
echo  ==========================================
echo.

:: Open index.html in the default browser
start "" %FRONTEND%

echo  [OK] Browser launched successfully.
echo.
pause
