@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 前端服务
color 0B

echo.
echo ================================================================
echo                      启动前端服务                            
echo ================================================================
echo.

:: 设置超时时间
set TIMEOUT_SECONDS=30

:: 检查Node.js是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装或未添加到PATH环境变量
    echo 请先安装Node.js 16+
    pause
    exit /b 1
)

:: 检查npm是否可用
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用
    echo 请检查Node.js安装是否完整
    pause
    exit /b 1
)

:: 检查frontend目录是否存在
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    echo 请确保在项目根目录运行此脚本
    pause
    exit /b 1
)

:: 检查package.json是否存在
if not exist "frontend\package.json" (
    echo [ERROR] frontend\package.json文件不存在
    echo 请检查前端代码是否完整
    pause
    exit /b 1
)

echo [INFO] 检查Node.js环境...
node --version
npm --version

cd frontend

:: 检查node_modules是否存在
if not exist "node_modules" (
    echo [INFO] node_modules不存在，正在安装依赖...
    npm install
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo [INFO] 检查依赖更新...
    npm list react >nul 2>&1
    if errorlevel 1 (
        echo [WARN] 依赖可能不完整，重新安装...
        npm install
        if errorlevel 1 (
            echo [ERROR] 依赖重新安装失败
            pause
            exit /b 1
        )
    )
)

:: 检查端口5173是否被占用
echo [INFO] 检查端口5173...
netstat -an | findstr :5173 >nul
if not errorlevel 1 (
    echo [WARN] 端口5173已被占用，尝试释放...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
        taskkill /pid %%a /f >nul 2>&1
    )
    timeout /t 2 >nul
)

echo.
echo [INFO] 启动Vite开发服务器...
echo [INFO] 服务地址: http://localhost:5173 (Vite默认端口)
echo [INFO] 超时设置: %TIMEOUT_SECONDS%秒
echo [INFO] 按 Ctrl+C 停止服务
echo.

:: 创建超时监控脚本
echo @echo off > ..\frontend_timeout.bat
echo title 前端启动超时监控 >> ..\frontend_timeout.bat
echo timeout /t %TIMEOUT_SECONDS% ^>nul >> ..\frontend_timeout.bat
echo echo. >> ..\frontend_timeout.bat
echo echo [TIMEOUT] 前端服务启动超时！ >> ..\frontend_timeout.bat
echo echo [INFO] 正在清理进程... >> ..\frontend_timeout.bat
echo taskkill /f /im node.exe ^>nul 2^>^&1 >> ..\frontend_timeout.bat
echo echo [INFO] 如果问题持续，请检查: >> ..\frontend_timeout.bat
echo echo   1. Node.js版本是否兼容 >> ..\frontend_timeout.bat
echo echo   2. 依赖包是否完整安装 >> ..\frontend_timeout.bat
echo echo   3. 端口5173是否被其他程序占用 >> ..\frontend_timeout.bat
echo pause >> ..\frontend_timeout.bat
echo del ..\frontend_timeout.bat ^>nul 2^>^&1 >> ..\frontend_timeout.bat

:: 启动超时监控（后台）
start /min "..\frontend_timeout.bat"

:: 启动开发服务器
npm run dev

:: 如果服务器停止，返回上级目录并清理
cd ..

:: 清理超时脚本
if exist "frontend_timeout.bat" (
    del "frontend_timeout.bat" >nul 2>&1
)

echo.
echo [INFO] 前端服务已停止
pause