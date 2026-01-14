@echo off
title Backend - Fast Start
color 0C

echo.
echo ================================================================
echo                    Backend - Fast Start                       
echo ================================================================
echo.

:: Quick environment check
echo [INFO] Quick environment check...
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found in PATH
    echo [INFO] Please install Python 3.8+ from https://python.org/
    pause
    exit /b 1
)

echo [OK] Python is available

:: Check project structure
echo [INFO] Checking project structure...
if not exist "..\backend" (
    echo [ERROR] backend directory not found
    pause
    exit /b 1
)

if not exist "..\sports-api\main.py" (
    echo [ERROR] main.py not found
    pause
    exit /b 1
)

echo [OK] Project structure is valid

:: Show Python version
echo [INFO] Environment info:
for /f "tokens=*" %%i in ('python --version 2^>nul') do echo   Python: %%i

:: Go to backend directory
echo [INFO] Entering backend directory...
cd ..\backend

:: Quick dependency check
echo [INFO] Checking basic dependencies...
python -c "import fastapi, uvicorn" >nul 2>&1
if errorlevel 1 (
    echo [WARN] FastAPI/Uvicorn not found, installing basic dependencies...
    pip install fastapi uvicorn sqlalchemy pydantic
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed
        pause
        cd ..\start-bat
        exit /b 1
    )
    echo [OK] Basic dependencies installed
) else (
    echo [OK] Basic dependencies available
)

:: Quick port check and release
echo [INFO] Checking port 8001...
netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] Port 8001 occupied, releasing...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 1 >nul
    echo [OK] Port released
) else (
    echo [OK] Port 8001 is available
)

:: Start service
echo.
echo ================================================================
echo [INFO] Starting FastAPI server...
echo [INFO] Service URL: http://localhost:8001
echo [INFO] Press Ctrl+C to stop service
echo ================================================================
echo.

python main.py

:: Cleanup and return
cd ..\start-bat
echo.
echo [INFO] Backend service stopped
echo [INFO] Returned to start-bat directory
pause