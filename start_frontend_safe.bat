@echo off
chcp 65001 >nul
title 前端安全启动
color 0B

echo.
echo ================================================================
echo                     前端安全启动                              
echo ================================================================
echo.

:: 基本检查
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    exit /b 1
)

cd frontend

if not exist "package.json" (
    echo [ERROR] package.json不存在
    pause
    exit /b 1
)

:: 检查Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装
    pause
    exit /b 1
)

echo [INFO] Node.js版本:
node --version

:: 检查npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用
    pause
    exit /b 1
)

echo [INFO] npm版本:
npm --version

:: 检查依赖
if not exist "node_modules" (
    echo [INFO] 安装依赖...
    npm install
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
)

:: 检查端口
echo [INFO] 检查端口5173...
netstat -an | findstr :5173 >nul
if not errorlevel 1 (
    echo [WARN] 端口5173已被占用
    echo [INFO] 尝试释放端口...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
        taskkill /pid %%a /f >nul 2>&1
    )
    timeout /t 2 >nul
)

echo.
echo [INFO] 准备启动前端服务...
echo [INFO] 服务将在 http://localhost:5173 运行
echo [INFO] 如果30秒内未启动成功，将自动退出
echo.
echo [WARN] 这是一个开发服务器，会持续运行
echo [WARN] 请在新打开的窗口中按 Ctrl+C 停止服务
echo.

:: 创建超时脚本
echo @echo off > timeout_check.bat
echo timeout /t 30 ^>nul >> timeout_check.bat
echo echo [TIMEOUT] 前端启动超时，正在清理... >> timeout_check.bat
echo taskkill /f /im node.exe ^>nul 2^>^&1 >> timeout_check.bat
echo del timeout_check.bat ^>nul 2^>^&1 >> timeout_check.bat

:: 启动超时检查（后台）
start /min timeout_check.bat

:: 启动前端服务
echo [INFO] 启动Vite开发服务器...
npm run dev

:: 如果到达这里，说明服务已停止
echo.
echo [INFO] 前端服务已停止

:: 清理
if exist "timeout_check.bat" (
    del "timeout_check.bat" >nul 2>&1
)

cd ..
pause