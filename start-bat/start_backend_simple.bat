@echo off
title Backend - Simple Start
color 0C

echo.
echo ================================================================
echo                    Backend - Simple Start                     
echo ================================================================
echo.

:: Basic checks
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

:: Go to backend and start
echo [INFO] Starting backend service...
cd ..\backend

echo [INFO] Service URL: http://localhost:8001
echo [INFO] Press Ctrl+C to stop
echo.

python main.py

cd ..\start-bat
pause