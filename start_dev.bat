@echo off
chcp 65001 >nul
REM ========================================
REM 体测系统开发环境启动脚本
REM 自动启动前端和后端服务
REM ========================================

echo.
echo ========================================
echo   体测系统开发环境启动
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查Node.js是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Node.js，请先安装Node.js 16+
    pause
    exit /b 1
)

echo [✓] Python 和 Node.js 已安装
echo.

REM 检查后端目录
if not exist "sports-api" (
    echo [错误] 未找到 sports-api 目录
    pause
    exit /b 1
)

REM 检查前端目录
if not exist "sports-web" (
    echo [错误] 未找到 sports-web 目录
    pause
    exit /b 1
)

echo [✓] 项目目录检查通过
echo.

REM 检查前端依赖
if not exist "sports-web\node_modules" (
    echo [提示] 前端依赖未安装，正在安装...
    cd sports-web
    call npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        cd ..
        pause
        exit /b 1
    )
    cd ..
    echo [✓] 前端依赖安装完成
    echo.
)

REM 检查后端依赖（可选）
echo [提示] 确保后端Python依赖已安装
echo        如需安装: cd sports-api ^&^& pip install -r requirements.txt
echo.

REM 启动后端服务（新窗口）
echo ========================================
echo   启动后端服务 (端口 8000)
echo ========================================
start "体测系统-后端服务" cmd /k "cd sports-api && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
echo [✓] 后端服务启动中...
echo     访问地址: http://localhost:8000
echo     API文档: http://localhost:8000/docs
echo.

REM 等待后端启动
echo [提示] 等待后端服务启动 (3秒)...
timeout /t 3 /nobreak >nul

REM 启动前端服务（新窗口）
echo ========================================
echo   启动前端服务 (端口 5173)
echo ========================================
start "体测系统-前端服务" cmd /k "cd sports-web && npm run dev"
echo [✓] 前端服务启动中...
echo     访问地址: http://localhost:5173
echo.

REM 等待前端启动
echo [提示] 等待前端服务启动 (5秒)...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo   开发环境启动完成！
echo ========================================
echo.
echo   前端地址: http://localhost:5173
echo   后端地址: http://localhost:8000
echo   API文档:  http://localhost:8000/docs
echo.
echo   按任意键打开浏览器...
echo ========================================
pause >nul

REM 打开浏览器
start http://localhost:5173

echo.
echo [提示] 要停止服务，请关闭对应的命令行窗口
echo.
pause
