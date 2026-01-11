@echo off
chcp 65001 >nul
title 前端服务监控启动
color 0B

echo.
echo ================================================================
echo                   前端服务监控启动                            
echo ================================================================
echo.

:: 设置超时时间（秒）
set STARTUP_TIMEOUT=30
set CHECK_INTERVAL=2

:: 检查基本环境
echo [INFO] 检查环境...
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

echo [INFO] 环境检查完成

:: 检查端口5173是否被占用
echo [INFO] 检查端口5173...
netstat -an | findstr :5173 >nul
if not errorlevel 1 (
    echo [WARN] 端口5173已被占用
    set /p kill_port=是否终止占用进程? (Y/N): 
    if /i "%kill_port%"=="Y" (
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
            taskkill /pid %%a /f >nul 2>&1
        )
        echo [INFO] 已尝试释放端口5173
        timeout /t 2 >nul
    )
)

:: 创建监控脚本
echo [INFO] 创建监控脚本...
echo @echo off > monitor_frontend.bat
echo title 前端服务监控 >> monitor_frontend.bat
echo :MONITOR >> monitor_frontend.bat
echo timeout /t %CHECK_INTERVAL% ^>nul >> monitor_frontend.bat
echo netstat -an ^| findstr :5173 ^>nul >> monitor_frontend.bat
echo if not errorlevel 1 ( >> monitor_frontend.bat
echo   echo [%%time%%] 前端服务运行正常 - http://localhost:5173 >> monitor_frontend.bat
echo ^) else ( >> monitor_frontend.bat
echo   echo [%%time%%] 前端服务未检测到 >> monitor_frontend.bat
echo ^) >> monitor_frontend.bat
echo goto MONITOR >> monitor_frontend.bat

:: 启动监控（在后台）
echo [INFO] 启动服务监控...
start "前端监控" monitor_frontend.bat

:: 启动前端服务（在新窗口）
echo [INFO] 启动前端服务...
echo [INFO] 服务地址: http://localhost:5173
echo [INFO] 监控窗口已打开
echo [INFO] 按任意键停止服务...
echo.

start "前端服务" cmd /c "npm run dev"

:: 等待用户输入或超时
echo [INFO] 等待服务启动...
set /a elapsed=0
:WAIT_LOOP
timeout /t 1 >nul
set /a elapsed+=1

:: 检查服务是否启动
netstat -an | findstr :5173 >nul
if not errorlevel 1 (
    echo [SUCCESS] 前端服务已启动！
    echo [INFO] 访问地址: http://localhost:5173
    echo [INFO] 按任意键停止服务...
    pause >nul
    goto CLEANUP
)

:: 检查超时
if %elapsed% geq %STARTUP_TIMEOUT% (
    echo [TIMEOUT] 服务启动超时 (%STARTUP_TIMEOUT%秒)
    echo [INFO] 请检查前端服务窗口的错误信息
    echo [INFO] 按任意键清理并退出...
    pause >nul
    goto CLEANUP
)

goto WAIT_LOOP

:CLEANUP
echo.
echo [INFO] 正在停止服务...

:: 停止前端服务
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    echo [INFO] 停止前端进程 %%a
    taskkill /pid %%a /f >nul 2>&1
)

:: 停止Node.js进程
taskkill /f /im node.exe >nul 2>&1

:: 清理监控脚本
if exist "monitor_frontend.bat" (
    del "monitor_frontend.bat" >nul 2>&1
)

:: 关闭监控窗口
taskkill /f /fi "windowtitle eq 前端监控*" >nul 2>&1
taskkill /f /fi "windowtitle eq 前端服务*" >nul 2>&1

cd ..

echo [INFO] 清理完成
timeout /t 2 >nul