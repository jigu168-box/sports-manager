@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 前端服务 (Vite - 自定义端口)
color 0B

:: 获取端口参数
set PORT=%1
if "%PORT%"=="" set PORT=3000

echo.
echo ================================================================
echo                 启动前端服务 - Vite (端口: %PORT%)                            
echo ================================================================
echo.

:: 检查端口是否被占用
echo [INFO] 检查端口 %PORT% 是否可用...
netstat -an | findstr :%PORT% >nul
if not errorlevel 1 (
    echo [WARN] 端口 %PORT% 已被占用
    echo [INFO] 正在尝试释放端口...
    
    :: 尝试找到占用端口的进程并终止
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%PORT%') do (
        echo [INFO] 终止占用端口的进程 %%a
        taskkill /pid %%a /f >nul 2>&1
    )
    
    timeout /t 2 >nul
    
    :: 再次检查端口
    netstat -an | findstr :%PORT% >nul
    if not errorlevel 1 (
        echo [ERROR] 无法释放端口 %PORT%，请手动处理
        pause
        exit /b 1
    )
)

echo [INFO] 端口 %PORT% 可用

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
    )
)

echo.
echo [INFO] 启动Vite开发服务器 (端口: %PORT%)...
echo [INFO] 服务地址: http://localhost:%PORT%
echo [INFO] 超时设置: 30秒
echo [INFO] 按 Ctrl+C 停止服务
echo.

:: 创建超时监控脚本
echo @echo off > ..\frontend_custom_timeout.bat
echo title 前端自定义端口超时监控 >> ..\frontend_custom_timeout.bat
echo timeout /t 30 ^>nul >> ..\frontend_custom_timeout.bat
echo echo. >> ..\frontend_custom_timeout.bat
echo echo [TIMEOUT] 前端服务启动超时 (端口: %PORT%)！ >> ..\frontend_custom_timeout.bat
echo echo [INFO] 正在清理进程... >> ..\frontend_custom_timeout.bat
echo taskkill /f /im node.exe ^>nul 2^>^&1 >> ..\frontend_custom_timeout.bat
echo echo [INFO] 请检查端口 %PORT% 是否可用 >> ..\frontend_custom_timeout.bat
echo pause >> ..\frontend_custom_timeout.bat
echo del ..\frontend_custom_timeout.bat ^>nul 2^>^&1 >> ..\frontend_custom_timeout.bat

:: 启动超时监控（后台）
start /min "..\frontend_custom_timeout.bat"

:: Vite使用--port参数来设置端口
echo [INFO] 使用Vite启动前端服务...
npm run dev -- --port %PORT% --host 0.0.0.0

:: 如果服务器停止，返回上级目录并清理
cd ..

:: 清理超时脚本
if exist "frontend_custom_timeout.bat" (
    del "frontend_custom_timeout.bat" >nul 2>&1
)

echo.
echo [INFO] 前端服务已停止 (端口: %PORT%)
pause