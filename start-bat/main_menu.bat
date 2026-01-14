@echo off
title Sports Teaching System - Main Menu
color 0A

:MENU
cls
echo.
echo ================================================================
echo              Sports Teaching System - Main Menu               
echo ================================================================
echo.
echo   [1] Start Frontend Service (Basic)
echo   [2] Start Frontend Service (Fast)
echo   [3] Start Frontend Service (Simple)
echo.
echo   [4] Start Backend Service (Basic)
echo   [5] Start Backend Service (Fast)
echo   [6] Start Backend Service (Simple)
echo.
echo   [7] Start Both Services
echo   [8] Check System Status
echo   [9] Quick Fix Frontend
echo   [A] Stop All Services
echo.
echo   [H] Help and Instructions
echo   [0] Exit
echo.
echo ================================================================
echo.
set /p choice=Select option: 

if "%choice%"=="1" goto START_FRONTEND_BASIC
if "%choice%"=="2" goto START_FRONTEND_FAST
if "%choice%"=="3" goto START_FRONTEND_SIMPLE
if "%choice%"=="4" goto START_BACKEND_BASIC
if "%choice%"=="5" goto START_BACKEND_FAST
if "%choice%"=="6" goto START_BACKEND_SIMPLE
if "%choice%"=="7" goto START_BOTH
if "%choice%"=="8" goto CHECK_STATUS
if "%choice%"=="9" goto QUICK_FIX
if /i "%choice%"=="A" goto STOP_ALL
if /i "%choice%"=="H" goto HELP
if "%choice%"=="0" goto EXIT

echo Invalid choice, please try again...
timeout /t 2 >nul
goto MENU

:START_FRONTEND_BASIC
echo.
echo [INFO] Starting frontend service (Basic)...
call start_frontend_basic.bat
goto MENU

:START_FRONTEND_FAST
echo.
echo [INFO] Starting frontend service (Fast)...
call start_frontend_fast.bat
goto MENU

:START_FRONTEND_SIMPLE
echo.
echo [INFO] Starting frontend service (Simple)...
call start_frontend_simple.bat
goto MENU

:START_BACKEND_BASIC
echo.
echo [INFO] Starting backend service (Basic)...
call start_backend_basic.bat
goto MENU

:START_BACKEND_FAST
echo.
echo [INFO] Starting backend service (Fast)...
call start_backend_fast.bat
goto MENU

:START_BACKEND_SIMPLE
echo.
echo [INFO] Starting backend service (Simple)...
call start_backend_simple.bat
goto MENU

:START_BOTH
echo.
echo [INFO] Starting both services...
echo [INFO] Starting backend first...
start "Backend Service" cmd /c "call start_backend_fast.bat"
timeout /t 3 >nul
echo [INFO] Starting frontend...
start "Frontend Service" cmd /c "call start_frontend_fast.bat"
echo [INFO] Both services started in separate windows
pause
goto MENU

:CHECK_STATUS
echo.
echo [INFO] Checking system status...
call check_status.bat
goto MENU

:QUICK_FIX
echo.
echo [INFO] Running quick fix...
call quick_fix.bat
goto MENU

:STOP_ALL
echo.
echo [INFO] Stopping all services...
call stop_all.bat
goto MENU

:HELP
cls
echo.
echo ================================================================
echo                        Help and Instructions                   
echo ================================================================
echo.
echo [System Requirements]
echo - Node.js 18+ (for frontend)
echo - Python 3.8+ (for backend)
echo - npm (comes with Node.js)
echo.
echo [Menu Options]
echo [1] Start Frontend (Basic) - Full checks and validation
echo [2] Start Frontend (Fast) - Quick checks, faster startup
echo [3] Start Frontend (Simple) - Minimal checks, direct start
echo [4] Start Backend (Basic) - Full environment setup with venv
echo [5] Start Backend (Fast) - Quick checks, basic dependencies
echo [6] Start Backend (Simple) - Minimal checks, direct start
echo [7] Start Both - Starts both services in separate windows
echo [8] Check Status - Shows system and service status
echo [9] Quick Fix - Fixes common frontend issues
echo [A] Stop All - Stops all running services
echo.
echo [Service URLs]
echo Frontend: http://localhost:5173
echo Backend: http://localhost:8001
echo.
echo [Troubleshooting]
echo 1. If frontend fails to start, try Quick Fix (option 5)
echo 2. If ports are occupied, use Stop All (option 6) first
echo 3. Check system status (option 4) to verify environment
echo 4. Ensure you have Node.js 18+ and Python 3.8+ installed
echo.
echo [File Locations]
echo - Frontend code: ../sports-web/
echo - Backend code: ../sports-api/
echo - This menu: start-bat/main_menu.bat
echo.
echo ================================================================
pause
goto MENU

:EXIT
echo.
echo ================================================================
echo            Thank you for using Sports Teaching System!        
echo ================================================================
echo.
echo Services Status:
netstat -an | findstr ":5173 :8001" >nul 2>&1
if not errorlevel 1 (
    echo [INFO] Some services may still be running
    echo [INFO] Use option 6 to stop all services if needed
) else (
    echo [INFO] No services detected running
)
echo.
timeout /t 3 >nul
exit