@echo off
title Frontend Service
color 0B

echo.
echo ================================================================
echo                    Frontend Service Startup                    
echo ================================================================
echo.

echo [INFO] Checking environment...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not installed
    echo [INFO] Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)

npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm not available
    pause
    exit /b 1
)

if not exist "frontend" (
    echo [ERROR] frontend directory not found
    echo [INFO] Please run from project root directory
    pause
    exit /b 1
)

if not exist "frontend\package.json" (
    echo [ERROR] package.json not found
    pause
    exit /b 1
)

echo [INFO] Environment check passed

echo [INFO] Node.js version: 
node --version
echo [INFO] npm version: 
npm --version

cd frontend

echo [INFO] Checking dependencies...
if not exist "node_modules" (
    echo [INFO] Installing dependencies...
    npm install
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed
        pause
        exit /b 1
    )
    echo [INFO] Dependencies installed successfully
) else (
    echo [INFO] Dependencies exist
)

echo [INFO] Checking port 5173...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] Port 5173 is occupied, trying to release...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 2 >nul
)

echo.
echo [INFO] Starting frontend service...
echo [INFO] Service URL: http://localhost:5173
echo [INFO] Press Ctrl+C to stop service
echo.

npm run dev

cd ..
echo.
echo [INFO] Frontend service stopped
echo [INFO] To restart, run this script again
pause