@echo off
title Frontend Service - Basic Start
color 0B

echo.
echo ================================================================
echo                    Frontend Service - Basic Start              
echo ================================================================
echo.

:: Check Node.js
echo [INFO] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not installed
    echo [INFO] Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)

:: Check npm
echo [INFO] Checking npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm not available
    pause
    exit /b 1
)

:: Check project structure
echo [INFO] Checking project structure...
if not exist "..\frontend" (
    echo [ERROR] frontend directory not found
    echo [INFO] Please run from project root or start-bat directory
    pause
    exit /b 1
)

if not exist "..\sports-web\package.json" (
    echo [ERROR] package.json not found
    pause
    exit /b 1
)

echo [INFO] Environment check passed

:: Show versions
echo [INFO] Node.js version: 
node --version
echo [INFO] npm version: 
npm --version

:: Go to frontend directory
cd ..\frontend

:: Check dependencies
echo [INFO] Checking dependencies...
if not exist "node_modules" (
    echo [INFO] Installing dependencies...
    npm install
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed
        pause
        cd ..\start-bat
        exit /b 1
    )
    echo [INFO] Dependencies installed successfully
) else (
    echo [INFO] Dependencies exist
)

:: Release port if occupied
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

:: Start service
echo.
echo [INFO] Starting frontend service...
echo [INFO] Service URL: http://localhost:5173
echo [INFO] Press Ctrl+C to stop service
echo.

npm run dev

:: Return to start-bat directory
cd ..\start-bat

echo.
echo [INFO] Frontend service stopped
pause