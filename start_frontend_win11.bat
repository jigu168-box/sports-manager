@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title 体育教学辅助系统 - 前端服务 (Windows 11)
color 0B

echo.
echo ================================================================
echo                   前端服务启动 (Windows 11)                   
echo ================================================================
echo.

:: 设置变量
set "FRONTEND_DIR=%~dp0frontend"
set "TIMEOUT_SECONDS=45"
set "MAX_RETRIES=3"
set "RETRY_COUNT=0"

:: Windows 11 兼容性检查
echo [INFO] 检查Windows版本...
for /f "tokens=4-5 delims=. " %%i in ('ver') do set VERSION=%%i.%%j
echo [INFO] Windows版本: %VERSION%

:: 检查管理员权限（Windows 11推荐）
net session >nul 2>&1
if errorlevel 1 (
    echo [WARN] 未以管理员身份运行，可能影响端口绑定
    echo [INFO] 如遇问题，请右键"以管理员身份运行"
) else (
    echo [INFO] 管理员权限检查通过
)

:RETRY_START
set /a RETRY_COUNT+=1
echo.
echo [INFO] 启动尝试 %RETRY_COUNT%/%MAX_RETRIES%
echo ----------------------------------------------------------------

:: 基础环境检查
echo [CHECK] Node.js环境...
where node >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未找到，请安装Node.js 18+
    echo [INFO] 下载地址: https://nodejs.org/
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js无法执行
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo [INFO] Node.js版本: %NODE_VERSION%

:: 检查npm
echo [CHECK] npm环境...
where npm >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm未找到
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('npm --version') do set NPM_VERSION=%%i
echo [INFO] npm版本: %NPM_VERSION%

:: 检查项目结构
echo [CHECK] 项目结构...
if not exist "%FRONTEND_DIR%" (
    echo [ERROR] frontend目录不存在: %FRONTEND_DIR%
    echo [INFO] 请确保在项目根目录运行此脚本
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\package.json" (
    echo [ERROR] package.json不存在
    pause
    exit /b 1
)

echo [INFO] 项目结构检查通过

:: 切换到frontend目录
pushd "%FRONTEND_DIR%"
if errorlevel 1 (
    echo [ERROR] 无法进入frontend目录
    pause
    exit /b 1
)

:: 检查和安装依赖
echo [CHECK] 依赖状态...
if not exist "node_modules" (
    echo [INFO] node_modules不存在，开始安装依赖...
    call :INSTALL_DEPS
    if errorlevel 1 goto INSTALL_FAILED
) else (
    echo [INFO] node_modules存在，检查依赖完整性...
    npm list react >nul 2>&1
    if errorlevel 1 (
        echo [WARN] 依赖不完整，重新安装...
        call :INSTALL_DEPS
        if errorlevel 1 goto INSTALL_FAILED
    ) else (
        echo [INFO] 依赖检查通过
    )
)

:: Windows 11 防火墙检查
echo [CHECK] 防火墙状态...
netsh advfirewall show allprofiles state >nul 2>&1
if not errorlevel 1 (
    echo [INFO] 防火墙检查完成，如遇连接问题请检查防火墙设置
)

:: 端口检查和清理
echo [CHECK] 端口5173状态...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [WARN] 端口5173已被占用
    echo [INFO] 尝试释放端口...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            echo [INFO] 终止进程 %%a
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 3 >nul
    
    :: 再次检查
    netstat -an | findstr ":5173" >nul 2>&1
    if not errorlevel 1 (
        echo [WARN] 端口仍被占用，将尝试使用其他端口
        set "USE_ALT_PORT=1"
    ) else (
        echo [INFO] 端口5173已释放
        set "USE_ALT_PORT=0"
    )
) else (
    echo [INFO] 端口5173可用
    set "USE_ALT_PORT=0"
)

:: 创建启动监控
echo [INFO] 创建启动监控...
echo @echo off > startup_monitor.bat
echo title 前端启动监控 >> startup_monitor.bat
echo set /a count=0 >> startup_monitor.bat
echo :MONITOR >> startup_monitor.bat
echo set /a count+=1 >> startup_monitor.bat
echo if %%count%% gtr %TIMEOUT_SECONDS% ( >> startup_monitor.bat
echo   echo [TIMEOUT] 前端服务启动超时！ >> startup_monitor.bat
echo   echo [INFO] 正在终止相关进程... >> startup_monitor.bat
echo   taskkill /f /im node.exe ^>nul 2^>^&1 >> startup_monitor.bat
echo   echo [INFO] 请检查错误信息并重试 >> startup_monitor.bat
echo   pause >> startup_monitor.bat
echo   exit /b 1 >> startup_monitor.bat
echo ^) >> startup_monitor.bat
echo timeout /t 1 ^>nul >> startup_monitor.bat
echo netstat -an ^| findstr ":5173" ^>nul 2^>^&1 >> startup_monitor.bat
echo if not errorlevel 1 ( >> startup_monitor.bat
echo   echo [SUCCESS] 前端服务已启动！访问: http://localhost:5173 >> startup_monitor.bat
echo   echo [INFO] 按任意键停止服务... >> startup_monitor.bat
echo   pause ^>nul >> startup_monitor.bat
echo   taskkill /f /im node.exe ^>nul 2^>^&1 >> startup_monitor.bat
echo   del startup_monitor.bat ^>nul 2^>^&1 >> startup_monitor.bat
echo   exit /b 0 >> startup_monitor.bat
echo ^) >> startup_monitor.bat
echo goto MONITOR >> startup_monitor.bat

:: 启动监控（后台）
start /min "启动监控" startup_monitor.bat

:: 启动开发服务器
echo.
echo [INFO] 启动Vite开发服务器...
echo [INFO] 服务地址: http://localhost:5173
echo [INFO] 超时设置: %TIMEOUT_SECONDS%秒
echo [INFO] 按 Ctrl+C 停止服务
echo.

if "%USE_ALT_PORT%"=="1" (
    echo [INFO] 使用备用端口启动...
    npm run dev -- --port 5174
) else (
    npm run dev
)

:: 检查启动结果
if errorlevel 1 (
    echo [ERROR] 前端服务启动失败
    if %RETRY_COUNT% lss %MAX_RETRIES% (
        echo [INFO] 准备重试...
        timeout /t 3 >nul
        popd
        goto RETRY_START
    ) else (
        echo [ERROR] 已达到最大重试次数，启动失败
        goto CLEANUP
    )
)

goto CLEANUP

:INSTALL_DEPS
echo [INFO] 清理npm缓存...
npm cache clean --force >nul 2>&1

echo [INFO] 安装依赖包...
npm install --no-audit --no-fund
if errorlevel 1 (
    echo [ERROR] 依赖安装失败
    return 1
)

echo [INFO] 验证关键依赖...
npm list react vite >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 关键依赖验证失败
    return 1
)

echo [INFO] 依赖安装完成
return 0

:INSTALL_FAILED
echo [ERROR] 依赖安装失败
if %RETRY_COUNT% lss %MAX_RETRIES% (
    echo [INFO] 准备重试...
    timeout /t 5 >nul
    popd
    goto RETRY_START
) else (
    echo [ERROR] 已达到最大重试次数
    goto CLEANUP
)

:CLEANUP
echo.
echo [INFO] 清理临时文件...

:: 清理监控脚本
if exist "startup_monitor.bat" (
    del "startup_monitor.bat" >nul 2>&1
)

:: 返回原目录
popd

echo [INFO] 前端服务已停止
echo [INFO] 如需重新启动，请运行此脚本
pause
exit /b 0