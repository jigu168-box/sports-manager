@echo off
title Frontend Launcher CN
color 0B

:MENU
cls
echo.
echo ================================================================
echo                    Frontend Service Launcher                   
echo ================================================================
echo.
echo   [1] Simple Start (Recommended)
echo   [2] Quick Fix and Start
echo   [3] Standard Start
echo   [4] Monitored Start
echo   [5] PowerShell Start
echo   [6] Enhanced Start
echo   [7] Custom Port Start
echo.
echo   [D] Diagnostic Tool
echo   [F] Quick Fix Tool
echo   [H] Help
echo   [M] Main Menu
echo   [0] Exit
echo.
echo ================================================================
echo.
set /p choice=Select option: 

if "%choice%"=="1" goto SIMPLE
if "%choice%"=="2" goto QUICKFIX
if "%choice%"=="3" goto STANDARD
if "%choice%"=="4" goto MONITORED
if "%choice%"=="5" goto POWERSHELL
if "%choice%"=="6" goto ENHANCED
if "%choice%"=="7" goto CUSTOM
if /i "%choice%"=="D" goto DIAGNOSE
if /i "%choice%"=="F" goto FIX
if /i "%choice%"=="H" goto HELP
if /i "%choice%"=="M" goto MAINMENU
if "%choice%"=="0" goto EXIT

echo Invalid choice, try again...
timeout /t 2 >nul
goto MENU

:SIMPLE
echo.
echo [INFO] Starting Simple Frontend...
if exist "start_frontend_simple_win11.bat" (
    call start_frontend_simple_win11.bat
) else (
    echo [ERROR] Script not found, trying manual start...
    if exist "frontend" (
        cd frontend
        npm run dev
        cd ..
    )
)
goto MENU

:QUICKFIX
echo.
echo [INFO] Quick Fix and Start...
if exist "quick_fix_frontend.bat" (
    call quick_fix_frontend.bat
) else (
    echo [INFO] Manual fix...
    if exist "frontend" (
        cd frontend
        npm cache clean --force
        npm install
        npm run dev
        cd ..
    )
)
goto MENU

:STANDARD
echo.
echo [INFO] Starting Standard Frontend...
if exist "start_frontend.bat" (
    call start_frontend.bat
) else (
    goto SIMPLE
)
goto MENU

:MONITORED
echo.
echo [INFO] Starting Monitored Frontend...
if exist "start_frontend_monitored.bat" (
    call start_frontend_monitored.bat
) else (
    goto SIMPLE
)
goto MENU

:POWERSHELL
echo.
echo [INFO] Starting PowerShell Frontend...
if exist "start_frontend_win11.ps1" (
    powershell -ExecutionPolicy Bypass -File "start_frontend_win11.ps1"
) else (
    goto SIMPLE
)
goto MENU

:ENHANCED
echo.
echo [INFO] Starting Enhanced Frontend...
if exist "start_frontend_win11.bat" (
    call start_frontend_win11.bat
) else (
    goto SIMPLE
)
goto MENU

:CUSTOM
echo.
echo [INFO] Custom Port Start...
set /p port=Enter port (default 5173): 
if "%port%"=="" set port=5173
if exist "frontend" (
    cd frontend
    npm run dev -- --port %port%
    cd ..
)
goto MENU

:DIAGNOSE
echo.
echo [INFO] Running Diagnostics...
echo --------------------------------
echo Node.js:
node --version 2>nul || echo Not installed
echo npm:
npm --version 2>nul || echo Not available
echo Frontend dir:
if exist "frontend" (echo OK) else (echo Missing)
echo Package.json:
if exist "frontend\package.json" (echo OK) else (echo Missing)
echo Port 5173:
netstat -an | findstr ":5173" >nul && echo Occupied || echo Available
echo --------------------------------
pause
goto MENU

:FIX
echo.
echo [INFO] Quick Fix...
if exist "frontend" (
    cd frontend
    echo Cleaning cache...
    npm cache clean --force
    echo Reinstalling...
    npm install
    cd ..
    echo Fix completed!
) else (
    echo Frontend directory not found!
)
pause
goto MENU

:HELP
cls
echo.
echo ================================================================
echo                            Help                               
echo ================================================================
echo.
echo Startup Options:
echo [1] Simple Start - Recommended for Windows 11
echo [2] Quick Fix - Solves common issues automatically
echo [3] Standard - Original startup script
echo [4] Monitored - With status monitoring
echo [5] PowerShell - Better Windows 11 compatibility
echo [6] Enhanced - Full features
echo [7] Custom Port - Specify custom port
echo.
echo Troubleshooting:
echo [D] Diagnostic - Check system status
echo [F] Quick Fix - Clean cache and reinstall
echo.
echo If startup fails:
echo 1. Try Quick Fix and Start (option 2)
echo 2. Run Diagnostic (option D)
echo 3. Check Node.js version (18+)
echo 4. Run as administrator
echo.
echo ================================================================
pause
goto MENU

:MAINMENU
if exist "start_menu.bat" (
    call start_menu.bat
) else (
    echo Main menu not found
    pause
)
goto MENU

:EXIT
echo.
echo Thank you for using Frontend Launcher!
timeout /t 2 >nul
exit