@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 重启前端
color 0C

echo.
echo ================================================================
echo                      重启前端服务                            
echo ================================================================
echo.

echo [INFO] 正在停止前端服务...

:: 查找并终止Node.js进程
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq node.exe" /fo table /nh 2^>nul') do (
    echo [INFO] 终止进程 %%i
    taskkill /pid %%i /f >nul 2>&1
)

:: 终止npm相关进程
taskkill /f /im npm.cmd >nul 2>&1

echo [INFO] 等待进程完全停止...
timeout /t 3 >nul

:: 清理npm缓存
echo [INFO] 清理前端缓存...
if exist "frontend\node_modules\.cache" (
    rmdir /s /q "frontend\node_modules\.cache" >nul 2>&1
    echo [INFO] 已清理React缓存
)

:: 清理可能的临时文件
if exist "frontend\.next" (
    rmdir /s /q "frontend\.next" >nul 2>&1
)

if exist "frontend\build" (
    echo [INFO] 清理旧的构建文件...
    rmdir /s /q "frontend\build" >nul 2>&1
)

echo [INFO] 缓存清理完成

:: 重新启动前端服务
echo [INFO] 重新启动前端服务...
echo.

call start_frontend.bat