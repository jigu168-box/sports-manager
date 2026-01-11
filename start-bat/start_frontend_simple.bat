@echo off
title Frontend - Simple Start
color 0B

echo.
echo ================================================================
echo                    Frontend - Simple Start                    
echo ================================================================
echo.

:: Basic checks
if not exist "..\frontend" (
    echo [ERROR] frontend directory not found
    pause
    exit /b 1
)

:: Go to frontend and start
echo [INFO] Starting frontend service...
cd ..\frontend

echo [INFO] Service URL: http://localhost:5173
echo [INFO] Press Ctrl+C to stop
echo.

npm run dev

cd ..\start-bat
pause