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
echo   [1] Start Backend Service (FastAPI - Port 8001)
echo   [2] Start Frontend Service (Vite - Port 5173)
echo   [3] Start Both Services
echo   [4] Restart Backend Service
echo   [5] Restart Frontend Service
echo   [6] Restart All Services
echo   [7] Stop All Services
echo   [8] Check Service Status
echo   [9] System Health Check
echo.
echo   [F] Frontend Launcher (Windows 11 Optimized)
echo   [D] Frontend Diagnostics
echo   [Q] Quick Fix Frontend
echo.
echo   [A] Custom Backend Port
echo   [B] Custom Frontend Port
echo   [C] Port Manager
echo   [S] Smart Start
echo.
echo   [0] Exit
echo.
echo ================================================================
echo.
set /p choice=Select option: 

if "%choice%"=="1" goto START_BACKEND
if "%choice%"=="2" goto START_FRONTEND
if "%choice%"=="3" goto START_ALL
if "%choice%"=="4" goto RESTART_BACKEND
if "%choice%"=="5" goto RESTART_FRONTEND
if "%choice%"=="6" goto RESTART_ALL
if "%choice%"=="7" goto STOP_ALL
if "%choice%"=="8" goto CHECK_STATUS
if "%choice%"=="9" goto HEALTH_CHECK
if /i "%choice%"=="F" goto FRONTEND_LAUNCHER
if /i "%choice%"=="D" goto DIAGNOSE_FRONTEND
if /i "%choice%"=="Q" goto QUICK_FIX
if /i "%choice%"=="A" goto CUSTOM_BACKEND_PORT
if /i "%choice%"=="B" goto CUSTOM_FRONTEND_PORT
if /i "%choice%"=="C" goto PORT_MANAGER
if /i "%choice%"=="S" goto SMART_START
if "%choice%"=="0" goto EXIT

echo Invalid choice, please try again...
timeout /t 2 >nul
goto MENU

:START_BACKEND
echo.
echo [INFO] Starting backend service...
if exist "start_backend.bat" (
    call start_backend.bat
) else (
    echo [ERROR] start_backend.bat not found
    pause
)
goto MENU

:START_FRONTEND
echo.
echo [INFO] Starting frontend service...
if exist "start_frontend_clean.bat" (
    call start_frontend_clean.bat
) else if exist "start_frontend.bat" (
    call start_frontend.bat
) else (
    echo [INFO] Manual frontend start...
    if exist "frontend" (
        cd frontend
        npm run dev
        cd ..
    ) else (
        echo [ERROR] frontend directory not found
        pause
    )
)
goto MENU

:START_ALL
echo.
echo [INFO] Starting both services...
if exist "start_all.bat" (
    call start_all.bat
) else (
    echo [INFO] Starting services individually...
    start "Backend" cmd /c "call start_backend.bat"
    timeout /t 2 >nul
    start "Frontend" cmd /c "call start_frontend_clean.bat"
)
goto MENU

:RESTART_BACKEND
echo.
echo [INFO] Restarting backend service...
if exist "restart_backend.bat" (
    call restart_backend.bat
) else (
    echo [INFO] Manual restart...
    taskkill /f /im python.exe >nul 2>&1
    timeout /t 2 >nul
    goto START_BACKEND
)
goto MENU

:RESTART_FRONTEND
echo.
echo [INFO] Restarting frontend service...
if exist "restart_frontend.bat" (
    call restart_frontend.bat
) else (
    echo [INFO] Manual restart...
    taskkill /f /im node.exe >nul 2>&1
    timeout /t 2 >nul
    goto START_FRONTEND
)
goto MENU

:RESTART_ALL
echo.
echo [INFO] Restarting all services...
if exist "restart_all.bat" (
    call restart_all.bat
) else (
    echo [INFO] Manual restart all...
    taskkill /f /im python.exe >nul 2>&1
    taskkill /f /im node.exe >nul 2>&1
    timeout /t 3 >nul
    goto START_ALL
)
goto MENU

:STOP_ALL
echo.
echo [INFO] Stopping all services...
if exist "stop_all.bat" (
    call stop_all.bat
) else (
    echo [INFO] Manual stop...
    taskkill /f /im node.exe >nul 2>&1
    taskkill /f /im python.exe >nul 2>&1
    echo [INFO] All services stopped
    pause
)
goto MENU

:CHECK_STATUS
echo.
echo [INFO] Checking service status...
echo ----------------------------------------------------------------
echo Backend Service (Port 8001):
netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo   [OK] Backend service is running
) else (
    echo   [X] Backend service is not running
)

echo Frontend Service (Port 5173):
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [OK] Frontend service is running
) else (
    echo   [X] Frontend service is not running
)

echo Node.js Processes:
tasklist /fi "imagename eq node.exe" 2>nul | findstr "node.exe" >nul
if not errorlevel 1 (
    echo   [OK] Node.js processes found
) else (
    echo   [X] No Node.js processes
)

echo Python Processes:
tasklist /fi "imagename eq python.exe" 2>nul | findstr "python.exe" >nul
if not errorlevel 1 (
    echo   [OK] Python processes found
) else (
    echo   [X] No Python processes
)
echo ----------------------------------------------------------------
pause
goto MENU

:HEALTH_CHECK
echo.
echo [INFO] System health check...
if exist "health_check.bat" (
    call health_check.bat
) else (
    echo [INFO] Basic health check...
    echo --------------------------------
    echo Node.js:
    node --version 2>nul || echo Not installed
    echo npm:
    npm --version 2>nul || echo Not available
    echo Python:
    python --version 2>nul || echo Not installed
    echo Project Structure:
    if exist "frontend" (echo   frontend: OK) else (echo   frontend: Missing)
    if exist "backend" (echo   backend: OK) else (echo   backend: Missing)
    echo --------------------------------
    pause
)
goto MENU

:FRONTEND_LAUNCHER
echo.
echo [INFO] Opening Frontend Launcher...
if exist "frontend_launcher_cn.bat" (
    call frontend_launcher_cn.bat
) else if exist "frontend_launcher.bat" (
    call frontend_launcher.bat
) else (
    echo [ERROR] Frontend launcher not found
    echo [INFO] Using direct frontend start...
    goto START_FRONTEND
)
goto MENU

:DIAGNOSE_FRONTEND
echo.
echo [INFO] Frontend diagnostics...
echo --------------------------------
echo Node.js Status:
node --version >nul 2>&1
if errorlevel 1 (
    echo   [X] Node.js not installed
) else (
    node --version
    echo   [OK] Node.js available
)

echo npm Status:
npm --version >nul 2>&1
if errorlevel 1 (
    echo   [X] npm not available
) else (
    npm --version
    echo   [OK] npm available
)

echo Project Structure:
if exist "frontend" (
    echo   [OK] frontend directory exists
) else (
    echo   [X] frontend directory missing
)

if exist "frontend\package.json" (
    echo   [OK] package.json exists
) else (
    echo   [X] package.json missing
)

echo Port 5173 Status:
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [!] Port 5173 is occupied
) else (
    echo   [OK] Port 5173 is available
)

if exist "frontend" (
    cd frontend
    echo Dependencies Status:
    if exist "node_modules" (
        echo   [OK] node_modules exists
    ) else (
        echo   [X] node_modules missing
    )
    cd ..
)
echo --------------------------------
pause
goto MENU

:QUICK_FIX
echo.
echo [INFO] Quick fix for frontend...
if exist "quick_fix_frontend.bat" (
    call quick_fix_frontend.bat
) else (
    echo [INFO] Manual quick fix...
    if exist "frontend" (
        cd frontend
        echo [INFO] Cleaning npm cache...
        npm cache clean --force
        echo [INFO] Removing node_modules...
        if exist "node_modules" (
            rmdir /s /q node_modules
        )
        echo [INFO] Reinstalling dependencies...
        npm install
        if errorlevel 1 (
            echo [ERROR] Installation failed
        ) else (
            echo [OK] Dependencies installed successfully
        )
        cd ..
    ) else (
        echo [ERROR] frontend directory not found
    )
    pause
)
goto MENU

:SMART_START
echo.
echo [INFO] Smart start...
if exist "smart_start.bat" (
    call smart_start.bat
) else (
    echo [INFO] Manual smart start...
    echo [INFO] Checking and starting services...
    
    netstat -an | findstr ":8001" >nul 2>&1
    if errorlevel 1 (
        echo [INFO] Starting backend on port 8001...
        start "Backend" cmd /c "call start_backend.bat"
        timeout /t 3 >nul
    ) else (
        echo [INFO] Backend already running on port 8001
    )
    
    netstat -an | findstr ":5173" >nul 2>&1
    if errorlevel 1 (
        echo [INFO] Starting frontend on port 5173...
        start "Frontend" cmd /c "call start_frontend_clean.bat"
    ) else (
        echo [INFO] Frontend already running on port 5173
    )
    
    echo [INFO] Smart start completed
    pause
)
goto MENU

:PORT_MANAGER
echo.
echo [INFO] Port manager...
if exist "port_manager.bat" (
    call port_manager.bat
) else (
    echo [INFO] Basic port management...
    echo --------------------------------
    echo Active ports:
    netstat -an | findstr ":5173 :8001"
    echo --------------------------------
    set /p action=Release ports? (Y/N): 
    if /i "%action%"=="Y" (
        echo [INFO] Releasing ports...
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
            taskkill /pid %%a /f >nul 2>&1
        )
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001"') do (
            taskkill /pid %%a /f >nul 2>&1
        )
        echo [INFO] Ports released
    )
    pause
)
goto MENU

:CUSTOM_BACKEND_PORT
echo.
echo [INFO] Custom backend port...
set /p backend_port=Enter backend port (default 8001): 
if "%backend_port%"=="" set backend_port=8001
if exist "start_backend_custom.bat" (
    call start_backend_custom.bat %backend_port%
) else (
    echo [ERROR] Custom backend script not found
    pause
)
goto MENU

:CUSTOM_FRONTEND_PORT
echo.
echo [INFO] Custom frontend port...
set /p frontend_port=Enter frontend port (default 5173): 
if "%frontend_port%"=="" set frontend_port=5173
if exist "frontend" (
    cd frontend
    echo [INFO] Starting frontend on port %frontend_port%...
    npm run dev -- --port %frontend_port%
    cd ..
) else (
    echo [ERROR] frontend directory not found
    pause
)
goto MENU

:EXIT
echo.
echo ================================================================
echo            Thank you for using Sports Teaching System!        
echo ================================================================
echo.
echo If you encounter problems:
echo 1. Use Frontend Launcher (Option F)
echo 2. Run Frontend Diagnostics (Option D)
echo 3. Try Quick Fix (Option Q)
echo 4. Check system requirements
echo.
timeout /t 3 >nul
exit