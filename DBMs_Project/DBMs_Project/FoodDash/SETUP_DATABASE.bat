@echo off
title FoodDash Database Setup
color 0D

echo.
echo  ==========================================
echo   FoodDash Database Setup
echo   This creates the full database from scratch.
echo   Run this ONCE on a new machine.
echo  ==========================================
echo.

:: Ask for MySQL password
set /p MYSQL_PASS=Enter your MySQL root password (press Enter if none): 

:: Check if mysql.exe is accessible
mysql --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo.
    echo  [ERROR] mysql command not found in PATH.
    echo.
    echo  Fix: Add MySQL bin folder to your system PATH.
    echo  Default location:
    echo    C:\Program Files\MySQL\MySQL Server 8.0\bin
    echo.
    echo  Steps:
    echo    1. Search "Environment Variables" in Windows search
    echo    2. Edit System Variables ^> Path ^> New
    echo    3. Paste: C:\Program Files\MySQL\MySQL Server 8.0\bin
    echo    4. Click OK and restart this window.
    echo.
    pause
    exit /b 1
)

echo  [OK] MySQL found.
echo.

:: Run all SQL files in correct order
set SQL="%~dp0FoodDash_sql"
set MYSQL_CMD=mysql -u root -p%MYSQL_PASS%

echo  [1/6] Creating database...
%MYSQL_CMD% < %SQL%\schema\01_create_database.sql
if errorlevel 1 goto :error

echo  [2/6] Creating tables...
%MYSQL_CMD% fooddash < %SQL%\schema\02_users.sql
%MYSQL_CMD% fooddash < %SQL%\schema\03_restaurants.sql
%MYSQL_CMD% fooddash < %SQL%\schema\04_menu_items.sql
%MYSQL_CMD% fooddash < %SQL%\schema\05_orders.sql
%MYSQL_CMD% fooddash < %SQL%\schema\06_order_items.sql
%MYSQL_CMD% fooddash < %SQL%\schema\07_delivery_details.sql
%MYSQL_CMD% fooddash < %SQL%\schema\08_cart_items.sql
%MYSQL_CMD% fooddash < %SQL%\schema\09_payments.sql
%MYSQL_CMD% fooddash < %SQL%\schema\10_order_tracking.sql
if errorlevel 1 goto :error

echo  [3/6] Creating stored procedures...
%MYSQL_CMD% fooddash < %SQL%\procedures\01_stored_procedures.sql
if errorlevel 1 goto :error

echo  [4/6] Creating views...
%MYSQL_CMD% fooddash < %SQL%\views\01_views.sql
if errorlevel 1 goto :error

echo  [5/6] Inserting seed data...
%MYSQL_CMD% fooddash < %SQL%\seed\01_seed_users_restaurants.sql
%MYSQL_CMD% fooddash < %SQL%\seed\02_seed_menu_items.sql
%MYSQL_CMD% fooddash < %SQL%\seed\03_seed_payments_demo_order.sql
if errorlevel 1 goto :error

echo  [6/6] Updating .env file...
set ENV_FILE="%~dp0backend\.env"
if not exist %ENV_FILE% (
    copy "%~dp0backend\.env.example" "%~dp0backend\.env" >nul
)
:: Write the password into .env
(
    echo DB_HOST=localhost
    echo DB_PORT=3306
    echo DB_USER=root
    echo DB_PASSWORD=%MYSQL_PASS%
    echo DB_NAME=fooddash
    echo SECRET_KEY=fooddash_secret_key_change_in_production
    echo PORT=5000
) > "%~dp0backend\.env"

echo.
color 0A
echo  ==========================================
echo   SUCCESS! Database is ready.
echo.
echo   Demo login: alex@food.com / 123
echo.
echo   Next steps:
echo     1. Run START_BACKEND.bat
echo     2. Run START_FRONTEND.bat
echo  ==========================================
echo.
pause
exit /b 0

:error
color 0C
echo.
echo  [ERROR] Something went wrong. Check the error above.
echo  Common causes:
echo    - Wrong MySQL password
echo    - MySQL service not running (open Services and start MySQL80)
echo    - Database already exists (this is OK to ignore)
echo.
pause
exit /b 1
