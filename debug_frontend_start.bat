@echo off
chcp 65001 >nul
title 调试前端启动
color 0B

echo.
echo ================================================================
echo                      调试前端启动                            
echo ================================================================
echo.

:: 检查Node.js是否安装
echo [DEBUG] 检查Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装或未添加到PATH环境变量
    pause
    exit /b 1
) else (
    echo [INFO] Node.js检查通过
    node --version
)

:: 检查npm是否可用
echo [DEBUG] 检查npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用
    pause
    exit /b 1
) else (
    echo [INFO] npm检查通过
    npm --version
)

:: 检查frontend目录是否存在
echo [DEBUG] 检查frontend目录...
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    echo 当前目录: %CD%
    dir
    pause
    exit /b 1
) else (
    echo [INFO] frontend目录存在
)

:: 检查package.json是否存在
echo [DEBUG] 检查package.json...
if not exist "frontend\package.json" (
    echo [ERROR] frontend\package.json文件不存在
    echo frontend目录内容:
    dir frontend
    pause
    exit /b 1
) else (
    echo [INFO] package.json存在
)

echo [DEBUG] 切换到frontend目录...
cd frontend
echo [INFO] 当前目录: %CD%

:: 检查node_modules是否存在
echo [DEBUG] 检查node_modules...
if not exist "node_modules" (
    echo [INFO] node_modules不存在，正在安装依赖...
    npm install
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo [INFO] node_modules存在
    
    echo [DEBUG] 检查React依赖...
    npm list react
    if errorlevel 1 (
        echo [WARN] React依赖检查失败，可能需要重新安装
        set /p reinstall=是否重新安装依赖? (Y/N): 
        if /i "%reinstall%"=="Y" (
            echo [INFO] 重新安装依赖...
            npm install
        )
    ) else (
        echo [INFO] React依赖检查通过
    )
)

echo.
echo [DEBUG] 检查Vite脚本...
npm run dev --help >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm run dev 命令不可用
    echo [INFO] 检查package.json中的scripts...
    type package.json | findstr "scripts" -A 10
    pause
    exit /b 1
) else (
    echo [INFO] Vite脚本检查通过
)

echo.
echo [INFO] 准备启动Vite开发服务器...
echo [INFO] 服务地址: http://localhost:5173
echo [INFO] 按 Ctrl+C 停止服务
echo.
echo [DEBUG] 执行命令: npm run dev
echo.

:: 启动开发服务器
npm run dev

:: 如果服务器停止，返回上级目录
cd ..
echo.
echo [INFO] 前端服务已停止
pause