@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 前端服务 (Windows 11 简化版)
color 0B

echo.
echo ================================================================
echo                   前端服务启动 (Windows 11)                   
echo ================================================================
echo.

:: 基础检查
echo [INFO] 检查环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装，请先安装Node.js 18+
    echo [INFO] 下载地址: https://nodejs.org/
    pause
    exit /b 1
)

npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用，请检查Node.js安装
    pause
    exit /b 1
)

if not exist "frontend" (
    echo [ERROR] frontend目录不存在，请在项目根目录运行
    pause
    exit /b 1
)

if not exist "frontend\package.json" (
    echo [ERROR] package.json不存在，请检查项目完整性
    pause
    exit /b 1
)

echo [INFO] 环境检查通过

:: 显示版本信息
echo [INFO] Node.js版本: 
node --version
echo [INFO] npm版本: 
npm --version

:: 进入frontend目录
cd frontend

:: 检查依赖
echo [INFO] 检查依赖...
if not exist "node_modules" (
    echo [INFO] 安装依赖中，请稍候...
    npm install
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
    echo [INFO] 依赖安装完成
) else (
    echo [INFO] 依赖已存在
)

:: 检查端口
echo [INFO] 检查端口5173...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] 端口5173已被占用，尝试释放...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 2 >nul
)

:: 启动服务
echo.
echo [INFO] 启动前端服务...
echo [INFO] 服务地址: http://localhost:5173
echo [INFO] 按 Ctrl+C 停止服务
echo.

:: 直接启动，不使用复杂的监控
npm run dev

:: 服务停止后的清理
cd ..
echo.
echo [INFO] 前端服务已停止
echo [INFO] 如需重新启动，请再次运行此脚本
pause