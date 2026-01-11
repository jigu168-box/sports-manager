@echo off
chcp 65001 >nul
title 简化前端启动
color 0B

echo.
echo ================================================================
echo                      简化前端启动                            
echo ================================================================
echo.

:: 基本检查
echo [INFO] 检查环境...
node --version
npm --version

echo [INFO] 检查目录...
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    exit /b 1
)

echo [INFO] 切换到frontend目录...
cd frontend

echo [INFO] 当前目录: %CD%

echo [INFO] 检查package.json...
if not exist "package.json" (
    echo [ERROR] package.json不存在
    pause
    exit /b 1
)

echo [INFO] 显示package.json中的scripts...
type package.json | findstr "scripts" -A 5

echo [INFO] 检查node_modules...
if not exist "node_modules" (
    echo [INFO] 安装依赖...
    npm install
)

echo.
echo [INFO] 启动前端服务...
echo [INFO] 如果成功，服务将在 http://localhost:5173 运行
echo.

npm run dev

cd ..
pause