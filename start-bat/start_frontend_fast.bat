@echo off
title Frontend Service - Fast Start
color 0B

echo.
echo ================================================================
echo                    Frontend Service - Fast Start              
echo ================================================================
echo.

:: Quick environment check
echo [INFO] Quick environment check...
where node >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found in PATH
    echo [INFO] Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm not found in PATH
    pause
    exit /b 1
)

echo [OK] Node.js and npm are available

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

echo [OK] Project structure is valid

:: Show versions quickly
echo [INFO] Environment info:
for /f "tokens=*" %%i in ('node --version 2^>nul') do echo   Node.js: %%i
for /f "tokens=*" %%i in ('npm --version 2^>nul') do echo   npm: %%i

:: Go to frontend directory
echo [INFO] Entering frontend directory...
cd ..\frontend

:: Quick dependency check
echo [INFO] Checking dependencies...
if not exist "node_modules" (
    echo [WARN] node_modules not found, installing...
    echo [INFO] This may take a few minutes...
    npm install --silent
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed
        pause
        cd ..\start-bat
        exit /b 1
    )
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies exist
)

:: Quick port check and release
echo [INFO] Checking port 5173...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] Port 5173 occupied, releasing...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 1 >nul
    echo [OK] Port released
) else (
    echo [OK] Port 5173 is available
)

:: Start service
echo.
echo ================================================================
echo [INFO] Starting Vite development server...
echo [INFO] Service URL: http://localhost:5173
echo [INFO] Press Ctrl+C to stop service
echo ================================================================
echo.

npm run dev

:: Cleanup and return
cd ..\start-bat
echo.
echo [INFO] Frontend service stopped
echo [INFO] Returned to start-bat directory
pause