@echo off
title System Status Check
color 0A

echo.
echo ================================================================
echo                      System Status Check                      
echo ================================================================
echo.

:: Check Node.js
echo [CHECK] Node.js Status:
node --version >nul 2>&1
if errorlevel 1 (
    echo   [X] Node.js not installed
) else (
    echo   [OK] Node.js installed
    node --version
)

:: Check npm
echo [CHECK] npm Status:
npm --version >nul 2>&1
if errorlevel 1 (
    echo   [X] npm not available
) else (
    echo   [OK] npm available
    npm --version
)

:: Check Python
echo [CHECK] Python Status:
python --version >nul 2>&1
if errorlevel 1 (
    echo   [X] Python not installed
) else (
    echo   [OK] Python installed
    python --version
)

:: Check project structure
echo [CHECK] Project Structure:
if exist "..\frontend" (
    echo   [OK] frontend directory exists
) else (
    echo   [X] frontend directory missing
)

if exist "..\backend" (
    echo   [OK] backend directory exists
) else (
    echo   [X] backend directory missing
)

if exist "..\sports-web\package.json" (
    echo   [OK] package.json exists
) else (
    echo   [X] package.json missing
)

:: Check dependencies
if exist "..\sports-web\node_modules" (
    echo   [OK] node_modules exists
) else (
    echo   [X] node_modules missing
)

:: Check ports
echo [CHECK] Port Status:
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [!] Port 5173 is occupied (Frontend may be running)
) else (
    echo   [OK] Port 5173 is available
)

netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo   [!] Port 8001 is occupied (Backend may be running)
) else (
    echo   [OK] Port 8001 is available
)

:: Check processes
echo [CHECK] Process Status:
tasklist /fi "imagename eq node.exe" 2>nul | findstr "node.exe" >nul
if not errorlevel 1 (
    echo   [!] Node.js processes running
) else (
    echo   [OK] No Node.js processes
)

tasklist /fi "imagename eq python.exe" 2>nul | findstr "python.exe" >nul
if not errorlevel 1 (
    echo   [!] Python processes running
) else (
    echo   [OK] No Python processes
)

echo.
echo ================================================================
echo                      Status Check Complete                    
echo ================================================================
echo.
pause