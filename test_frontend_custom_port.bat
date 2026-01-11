@echo off
chcp 65001 >nul
title 测试前端自定义端口启动
color 0A

echo.
echo ================================================================
echo                    测试前端自定义端口启动                      
echo ================================================================
echo.

:: 测试端口
set TEST_PORT=5555

echo [INFO] 测试端口: %TEST_PORT%
echo [INFO] 检查端口是否可用...

:: 检查端口是否被占用
netstat -an | findstr :%TEST_PORT% >nul
if not errorlevel 1 (
    echo [WARN] 端口 %TEST_PORT% 已被占用，请选择其他端口进行测试
    pause
    exit /b 1
)

echo [INFO] 端口 %TEST_PORT% 可用

:: 检查前端目录
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    exit /b 1
)

if not exist "frontend\package.json" (
    echo [ERROR] frontend\package.json不存在
    pause
    exit /b 1
)

echo [INFO] 前端项目结构检查通过

:: 检查Node.js和npm
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装
    pause
    exit /b 1
)

npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用
    pause
    exit /b 1
)

echo [INFO] Node.js环境检查通过

:: 检查依赖
cd frontend
if not exist "node_modules" (
    echo [WARN] node_modules不存在，需要先安装依赖
    echo [INFO] 运行 npm install...
    npm install
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        cd ..
        pause
        exit /b 1
    )
)

echo [INFO] 依赖检查通过

:: 测试Vite命令
echo [INFO] 测试Vite命令可用性...
npm run dev -- --help >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Vite命令不可用，请检查package.json中的scripts配置
    cd ..
    pause
    exit /b 1
)

echo [INFO] Vite命令检查通过

cd ..

echo.
echo [SUCCESS] 所有检查通过！
echo [INFO] 现在可以使用以下命令启动前端服务:
echo.
echo   start_frontend_custom.bat %TEST_PORT%
echo.
echo [INFO] 或者通过主菜单选择 [B] 自定义端口启动前端
echo.

pause