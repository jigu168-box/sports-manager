@echo off
title Backend Service - Basic Start
color 0C

echo.
echo ================================================================
echo                    Backend Service - Basic Start               
echo ================================================================
echo.

:: Check Python
echo [INFO] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not installed
    echo [INFO] Please install Python 3.8+ from https://python.org/
    pause
    exit /b 1
)

:: Check project structure
echo [INFO] Checking project structure...
if not exist "..\backend" (
    echo [ERROR] backend directory not found
    echo [INFO] Please run from project root or start-bat directory
    pause
    exit /b 1
)

if not exist "..\sports-api\main.py" (
    echo [ERROR] main.py not found
    pause
    exit /b 1
)

echo [INFO] Environment check passed

:: Show Python version
echo [INFO] Python version: 
python --version

:: Go to backend directory
cd ..\backend

:: Check dependencies
echo [INFO] Checking dependencies...
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Virtual environment creation failed
        pause
        cd ..\start-bat
        exit /b 1
    )
)

:: Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

:: Install dependencies
echo [INFO] Installing/updating dependencies...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo [WARN] Requirements installation had issues, continuing...
)

:: Release port if occupied
echo [INFO] Checking port 8001...
netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] Port 8001 is occupied, trying to release...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 2 >nul
)

:: Start service
echo.
echo [INFO] Starting backend service...
echo [INFO] Service URL: http://localhost:8001
echo [INFO] Press Ctrl+C to stop service
echo.

python main.py

:: Deactivate virtual environment
deactivate

:: Return to start-bat directory
cd ..\start-bat

echo.
echo [INFO] Backend service stopped
pause