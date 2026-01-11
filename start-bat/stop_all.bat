@echo off
title Stop All Services
color 0C

echo.
echo ================================================================
echo                        Stop All Services                      
echo ================================================================
echo.

echo [INFO] Stopping all services...

:: Stop Node.js processes
echo [INFO] Stopping Node.js processes...
taskkill /f /im node.exe >nul 2>&1
if errorlevel 1 (
    echo   [INFO] No Node.js processes to stop
) else (
    echo   [OK] Node.js processes stopped
)

:: Stop Python processes
echo [INFO] Stopping Python processes...
taskkill /f /im python.exe >nul 2>&1
if errorlevel 1 (
    echo   [INFO] No Python processes to stop
) else (
    echo   [OK] Python processes stopped
)

:: Release specific ports
echo [INFO] Releasing ports...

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

:: Verify ports are free
echo [INFO] Verifying ports are free...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [WARN] Port 5173 still occupied
) else (
    echo   [OK] Port 5173 is free
)

netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo   [WARN] Port 8001 still occupied
) else (
    echo   [OK] Port 8001 is free
)

echo.
echo ================================================================
echo                     All Services Stopped                     
echo ================================================================
echo.
pause