@echo off
title Quick Fix Tool
color 0E

echo.
echo ================================================================
echo                         Quick Fix Tool                         
echo ================================================================
echo.

echo [INFO] Starting quick fix process...

:: Check environment
echo [STEP 1/5] Checking environment...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not installed
    pause
    exit /b 1
)
echo [OK] Node.js available

npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm not available
    pause
    exit /b 1
)
echo [OK] npm available

if not exist "..\frontend" (
    echo [ERROR] frontend directory not found
    pause
    exit /b 1
)
echo [OK] frontend directory exists

:: Release ports
echo [STEP 2/5] Releasing occupied ports...
echo [INFO] Releasing port 5173...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173" 2^>nul') do (
    if "%%a" neq "" (
        taskkill /pid %%a /f >nul 2>&1
    )
)

echo [INFO] Releasing port 8001...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001" 2^>nul') do (
    if "%%a" neq "" (
        taskkill /pid %%a /f >nul 2>&1
    )
)

timeout /t 2 >nul
echo [OK] Ports released

:: Clean npm cache
echo [STEP 3/5] Cleaning npm cache...
cd ..\frontend
npm cache clean --force >nul 2>&1
echo [OK] npm cache cleaned

:: Remove and reinstall dependencies
echo [STEP 4/5] Reinstalling dependencies...
if exist "node_modules" (
    echo [INFO] Removing old node_modules...
    rmdir /s /q node_modules >nul 2>&1
)

echo [INFO] Installing fresh dependencies...
npm install --no-audit --no-fund
if errorlevel 1 (
    echo [ERROR] Dependency installation failed
    cd ..\start-bat
    pause
    exit /b 1
)
echo [OK] Dependencies installed

:: Verify installation
echo [STEP 5/5] Verifying installation...
npm list react >nul 2>&1
if errorlevel 1 (
    echo [WARN] React verification failed
) else (
    echo [OK] React verified
)

npm list vite >nul 2>&1
if errorlevel 1 (
    echo [WARN] Vite verification failed
) else (
    echo [OK] Vite verified
)

cd ..\start-bat

echo.
echo ================================================================
echo                        Fix Completed!                         
echo ================================================================
echo.
echo [SUCCESS] Quick fix process completed successfully
echo [INFO] You can now try starting the frontend service
echo [INFO] Use start_frontend_basic.bat to start frontend
echo.
pause