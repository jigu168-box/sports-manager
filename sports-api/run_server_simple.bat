@echo off
title Sports Tools Backend
cd /d "%~dp0"

echo [INFO] Checking Python environment...
python --version
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

echo [INFO] Starting Backend Server...
python main.py

pause
