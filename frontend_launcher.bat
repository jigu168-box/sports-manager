@echo off
chcp 65001 >nul 2>&1
title Frontend Service Launcher
color 0B

:LAUNCHER_MENU
cls
echo.
echo ================================================================
echo                    Frontend Service Launcher                   
echo                   Choose the Best Startup Method              
echo ================================================================
echo.
echo   [Recommended Options]
echo   [1] Simple Start (Windows 11 Optimized) - Recommended        
echo   [2] Quick Fix and Start - Solve Common Issues               
echo.
echo   [Standard Options]
echo   [3] Standard Start (Original Script)                        
echo   [4] Monitored Start (With Status Monitoring)                
echo.
echo   [Advanced Options]
echo   [5] PowerShell Start (Windows 11)                           
echo   [6] Enhanced Start (Full Features)                          
echo   [7] Custom Port Start                                       
echo.
echo   [Diagnostic Tools]
echo   [D] Startup Diagnostic Tool                                 
echo   [F] Quick Fix Tool                                          
echo   [H] Help and Instructions                                   
echo.
echo   [M] Return to Main Menu                                     
echo   [0] Exit                                                    
echo.
echo ================================================================
echo.
set /p choice=Please select an option: 

if "%choice%"=="1" goto SIMPLE_START
if "%choice%"=="2" goto QUICK_FIX_START
if "%choice%"=="3" goto STANDARD_START
if "%choice%"=="4" goto MONITORED_START
if "%choice%"=="5" goto POWERSHELL_START
if "%choice%"=="6" goto ENHANCED_START
if "%choice%"=="7" goto CUSTOM_PORT_START
if /i "%choice%"=="D" goto DIAGNOSE
if /i "%choice%"=="F" goto QUICK_FIX
if /i "%choice%"=="H" goto HELP
if /i "%choice%"=="M" goto MAIN_MENU
if "%choice%"=="0" goto EXIT

echo Invalid selection, please try again...
timeout /t 2 >nul
goto LAUNCHER_MENU

:SIMPLE_START
echo.
echo [INFO] Starting Simple Frontend Service (Windows 11 Optimized)...
if exist "start_frontend_simple_win11.bat" (
    call start_frontend_simple_win11.bat
) else (
    echo [ERROR] Simple startup script not found
    echo [INFO] Using standard startup...
    goto STANDARD_START
)
goto LAUNCHER_MENU

:QUICK_FIX_START
echo.
echo [INFO] Running Quick Fix and Start...
if exist "quick_fix_frontend.bat" (
    call quick_fix_frontend.bat
    echo.
    echo [INFO] Fix completed, now starting frontend service...
    timeout /t 2 >nul
    goto SIMPLE_START
) else (
    echo [ERROR] Quick fix script not found
    echo [INFO] Trying direct startup...
    goto SIMPLE_START
)

:STANDARD_START
echo.
echo [INFO] Starting Standard Frontend Service...
if exist "start_frontend.bat" (
    call start_frontend.bat
) else (
    echo [ERROR] Standard startup script not found
    echo [INFO] Trying manual startup...
    if exist "frontend" (
        cd frontend
        npm run dev
        cd ..
    ) else (
        echo [ERROR] frontend directory not found
        pause
    )
)
goto LAUNCHER_MENU

:MONITORED_START
echo.
echo [INFO] Starting Monitored Frontend Service...
if exist "start_frontend_monitored.bat" (
    call start_frontend_monitored.bat
) else (
    echo [ERROR] Monitored startup script not found
    echo [INFO] Using standard startup...
    goto STANDARD_START
)
goto LAUNCHER_MENU

:POWERSHELL_START
echo.
echo [INFO] Starting PowerShell Frontend Service...
if exist "start_frontend_win11.ps1" (
    powershell -ExecutionPolicy Bypass -File "start_frontend_win11.ps1"
) else (
    echo [ERROR] PowerShell startup script not found
    echo [INFO] Using simple startup...
    goto SIMPLE_START
)
goto LAUNCHER_MENU

:ENHANCED_START
echo.
echo [INFO] Starting Enhanced Frontend Service...
if exist "start_frontend_win11.bat" (
    call start_frontend_win11.bat
) else (
    echo [ERROR] Enhanced startup script not found
    echo [INFO] Using simple startup...
    goto SIMPLE_START
)
goto LAUNCHER_MENU

:CUSTOM_PORT_START
echo.
echo [INFO] Starting Frontend Service with Custom Port...
set /p custom_port=Enter port number (default 5173): 
if "%custom_port%"=="" set custom_port=5173

if exist "frontend" (
    cd frontend
    echo [INFO] Starting frontend service on port %custom_port%...
    npm run dev -- --port %custom_port%
    cd ..
) else (
    echo [ERROR] frontend directory not found
    pause
)
goto LAUNCHER_MENU

:DIAGNOSE
echo.
echo [INFO] Starting Diagnostic Tool...
if exist "diagnose_frontend_win11.bat" (
    call diagnose_frontend_win11.bat
) else if exist "diagnose_frontend_issues.bat" (
    call diagnose_frontend_issues.bat
) else (
    echo [ERROR] Diagnostic tool not found
    echo [INFO] Running basic check...
    echo ----------------------------------------------------------------
    echo [CHECK] Node.js: 
    node --version 2>nul || echo Not installed
    echo [CHECK] npm: 
    npm --version 2>nul || echo Not available
    echo [CHECK] frontend directory: 
    if exist "frontend" (echo Exists) else (echo Not found)
    echo [CHECK] package.json: 
    if exist "frontend\package.json" (echo Exists) else (echo Not found)
    echo ----------------------------------------------------------------
    pause
)
goto LAUNCHER_MENU

:QUICK_FIX
echo.
echo [INFO] Starting Quick Fix Tool...
if exist "quick_fix_frontend.bat" (
    call quick_fix_frontend.bat
) else (
    echo [ERROR] Quick fix tool not found
    echo [INFO] Running basic fix...
    if exist "frontend" (
        cd frontend
        echo [INFO] Cleaning npm cache...
        npm cache clean --force
        echo [INFO] Reinstalling dependencies...
        npm install
        cd ..
        echo [INFO] Basic fix completed
    ) else (
        echo [ERROR] frontend directory not found
    )
    pause
)
goto LAUNCHER_MENU

:HELP
cls
echo.
echo ================================================================
echo                        Help and Instructions                   
echo ================================================================
echo.
echo [Startup Method Description]
echo.
echo 1. Simple Start (Recommended)
echo    - Optimized for Windows 11
echo    - Removes complex monitoring for better stability
echo    - Includes basic error checking
echo    - Suitable for most users
echo.
echo 2. Quick Fix and Start
echo    - Automatically solves common issues
echo    - Cleans cache and reinstalls dependencies
echo    - Releases occupied ports
echo    - Use when encountering startup problems
echo.
echo 3. Standard Start
echo    - Uses original startup script
echo    - Includes full monitoring and timeout mechanisms
echo    - May be unstable on some Windows 11 systems
echo.
echo 4. Monitored Start
echo    - With real-time status monitoring
echo    - Shows startup progress
echo    - Suitable for debugging and monitoring
echo.
echo 5. PowerShell Start
echo    - Uses PowerShell script
echo    - Better Windows 11 compatibility
echo    - Supports advanced parameter configuration
echo.
echo 6. Enhanced Start
echo    - Includes full features and diagnostics
echo    - Supports retry mechanisms
echo    - Suitable for advanced users
echo.
echo [Troubleshooting]
echo.
echo If startup fails, try in this order:
echo 1. Use "Quick Fix and Start" (Option 2)
echo 2. Run diagnostic tool (Option D)
echo 3. Check Node.js version is 18+
echo 4. Ensure running in project root directory
echo 5. Run script as administrator
echo.
echo ================================================================
echo.
pause
goto LAUNCHER_MENU

:MAIN_MENU
echo.
echo [INFO] Returning to main menu...
if exist "start_menu.bat" (
    call start_menu.bat
) else if exist "start_menu_enhanced.bat" (
    call start_menu_enhanced.bat
) else (
    echo [ERROR] Main menu not found
    pause
)
goto LAUNCHER_MENU

:EXIT
echo.
echo Thank you for using Frontend Service Launcher!
timeout /t 2 >nul
exit