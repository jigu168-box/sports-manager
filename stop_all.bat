@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 停止服务
color 0C

echo.
echo ================================================================
echo                      停止所有服务                            
echo ================================================================
echo.

echo [INFO] 正在停止所有服务...

:: 停止Python/FastAPI进程
echo [INFO] 停止后端服务...
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo table /nh 2^>nul') do (
    tasklist /fi "pid eq %%i" /fo list | findstr /i uvicorn >nul
    if not errorlevel 1 (
        echo [INFO] 终止后端进程 %%i
        taskkill /pid %%i /f >nul 2>&1
    )
)

:: 强制终止所有Python进程（谨慎使用）
taskkill /f /im python.exe >nul 2>&1

:: 停止Node.js/React进程
echo [INFO] 停止前端服务...
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq node.exe" /fo table /nh 2^>nul') do (
    echo [INFO] 终止前端进程 %%i
    taskkill /pid %%i /f >nul 2>&1
)

:: 停止npm进程
taskkill /f /im npm.cmd >nul 2>&1
taskkill /f /im node.exe >nul 2>&1

:: 停止可能的其他相关进程
taskkill /f /im cmd.exe /fi "windowtitle eq 后端服务*" >nul 2>&1
taskkill /f /im cmd.exe /fi "windowtitle eq 前端服务*" >nul 2>&1

echo [INFO] 等待所有进程完全停止...
timeout /t 3 >nul

:: 检查是否还有相关进程
echo [INFO] 检查剩余进程...
tasklist /fi "imagename eq python.exe" /fo table /nh 2>nul | findstr python >nul
if not errorlevel 1 (
    echo [WARN] 仍有Python进程在运行
)

tasklist /fi "imagename eq node.exe" /fo table /nh 2>nul | findstr node >nul
if not errorlevel 1 (
    echo [WARN] 仍有Node.js进程在运行
)

echo.
echo [INFO] 所有服务停止完成
echo [INFO] 如果仍有进程残留，请手动检查任务管理器

pause