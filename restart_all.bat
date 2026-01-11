@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 重启全部服务
color 0C

echo.
echo ================================================================
echo                    重启全部服务                              
echo ================================================================
echo.

echo [INFO] 正在停止所有服务...

:: 停止所有服务
call stop_all.bat

echo.
echo [INFO] 等待服务完全停止...
timeout /t 5 >nul

:: 清理缓存
echo [INFO] 清理系统缓存...

:: 清理Python缓存
if exist "backend\__pycache__" (
    rmdir /s /q "backend\__pycache__" >nul 2>&1
    echo [INFO] 已清理Python缓存
)

for /r backend %%f in (*.pyc) do (
    del "%%f" >nul 2>&1
)

:: 清理前端缓存
if exist "frontend\node_modules\.cache" (
    rmdir /s /q "frontend\node_modules\.cache" >nul 2>&1
    echo [INFO] 已清理React缓存
)

if exist "frontend\.next" (
    rmdir /s /q "frontend\.next" >nul 2>&1
)

echo [INFO] 缓存清理完成

:: 重新启动所有服务
echo.
echo [INFO] 重新启动所有服务...
echo.

call start_all.bat