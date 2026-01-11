@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title Windows 11 前端启动诊断
color 0E

echo.
echo ================================================================
echo                Windows 11 前端启动问题诊断                    
echo ================================================================
echo.

:: 创建诊断报告文件
set "REPORT_FILE=frontend_diagnosis_win11.txt"
echo Windows 11 前端启动诊断报告 > %REPORT_FILE%
echo 诊断时间: %date% %time% >> %REPORT_FILE%
echo. >> %REPORT_FILE%

:: 系统信息
echo [INFO] 收集系统信息...
echo ----------------------------------------------------------------
echo [CHECK] Windows版本:
for /f "tokens=4-5 delims=. " %%i in ('ver') do (
    set VERSION=%%i.%%j
    echo   Windows版本: !VERSION!
    echo Windows版本: !VERSION! >> %REPORT_FILE%
)

echo [CHECK] 系统架构:
echo %PROCESSOR_ARCHITECTURE%
echo 系统架构: %PROCESSOR_ARCHITECTURE% >> %REPORT_FILE%

echo [CHECK] PowerShell版本:
powershell -Command "$PSVersionTable.PSVersion" 2>nul
if errorlevel 1 (
    echo   PowerShell不可用或版本过低
    echo PowerShell: 不可用 >> %REPORT_FILE%
) else (
    powershell -Command "$PSVersionTable.PSVersion" >> %REPORT_FILE% 2>&1
)

:: 权限检查
echo.
echo [INFO] 检查权限和策略...
echo ----------------------------------------------------------------
echo [CHECK] 管理员权限:
net session >nul 2>&1
if errorlevel 1 (
    echo   [✗] 未以管理员身份运行
    echo 管理员权限: 否 >> %REPORT_FILE%
) else (
    echo   [✓] 管理员权限
    echo 管理员权限: 是 >> %REPORT_FILE%
)

echo [CHECK] 执行策略:
powershell -Command "Get-ExecutionPolicy" >> %REPORT_FILE% 2>&1

:: Node.js环境
echo.
echo [INFO] 检查Node.js环境...
echo ----------------------------------------------------------------
echo [CHECK] Node.js安装:
where node >nul 2>&1
if errorlevel 1 (
    echo   [✗] Node.js未找到
    echo Node.js: 未安装 >> %REPORT_FILE%
) else (
    echo   [✓] Node.js已安装
    node --version
    echo Node.js版本: >> %REPORT_FILE%
    node --version >> %REPORT_FILE% 2>&1
    echo Node.js路径: >> %REPORT_FILE%
    where node >> %REPORT_FILE% 2>&1
)

echo [CHECK] npm状态:
where npm >nul 2>&1
if errorlevel 1 (
    echo   [✗] npm未找到
    echo npm: 未安装 >> %REPORT_FILE%
) else (
    echo   [✓] npm已安装
    npm --version
    echo npm版本: >> %REPORT_FILE%
    npm --version >> %REPORT_FILE% 2>&1
    echo npm路径: >> %REPORT_FILE%
    where npm >> %REPORT_FILE% 2>&1
)

:: 项目结构
echo.
echo [INFO] 检查项目结构...
echo ----------------------------------------------------------------
echo [CHECK] 当前目录:
echo   %CD%
echo 当前目录: %CD% >> %REPORT_FILE%

echo [CHECK] frontend目录:
if exist "frontend" (
    echo   [✓] frontend目录存在
    echo frontend目录: 存在 >> %REPORT_FILE%
) else (
    echo   [✗] frontend目录不存在
    echo frontend目录: 不存在 >> %REPORT_FILE%
    echo.
    echo [INFO] 当前目录内容:
    dir /b
    echo 当前目录内容: >> %REPORT_FILE%
    dir /b >> %REPORT_FILE%
)

echo [CHECK] package.json:
if exist "frontend\package.json" (
    echo   [✓] package.json存在
    echo package.json: 存在 >> %REPORT_FILE%
) else (
    echo   [✗] package.json不存在
    echo package.json: 不存在 >> %REPORT_FILE%
)

:: 依赖检查
if exist "frontend" (
    echo.
    echo [INFO] 检查依赖状态...
    echo ----------------------------------------------------------------
    pushd frontend
    
    echo [CHECK] node_modules:
    if exist "node_modules" (
        echo   [✓] node_modules存在
        echo node_modules: 存在 >> ..\%REPORT_FILE%
        
        echo [CHECK] 关键依赖:
        npm list react >nul 2>&1
        if errorlevel 1 (
            echo   [✗] React依赖有问题
            echo React依赖: 有问题 >> ..\%REPORT_FILE%
        ) else (
            echo   [✓] React依赖正常
            echo React依赖: 正常 >> ..\%REPORT_FILE%
        )
        
        npm list vite >nul 2>&1
        if errorlevel 1 (
            echo   [✗] Vite依赖有问题
            echo Vite依赖: 有问题 >> ..\%REPORT_FILE%
        ) else (
            echo   [✓] Vite依赖正常
            echo Vite依赖: 正常 >> ..\%REPORT_FILE%
        )
    ) else (
        echo   [✗] node_modules不存在
        echo node_modules: 不存在 >> ..\%REPORT_FILE%
    )
    
    echo [CHECK] npm scripts:
    if exist "package.json" (
        findstr "dev" package.json >nul
        if errorlevel 1 (
            echo   [✗] dev脚本未找到
            echo dev脚本: 未找到 >> ..\%REPORT_FILE%
        ) else (
            echo   [✓] dev脚本存在
            echo dev脚本: 存在 >> ..\%REPORT_FILE%
            echo dev脚本内容: >> ..\%REPORT_FILE%
            findstr "dev" package.json >> ..\%REPORT_FILE%
        )
    )
    
    popd
)

:: 网络和端口
echo.
echo [INFO] 检查网络和端口...
echo ----------------------------------------------------------------
echo [CHECK] 端口5173占用:
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [!] 端口5173已被占用
    echo 端口5173: 被占用 >> %REPORT_FILE%
    echo 占用进程: >> %REPORT_FILE%
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            echo   PID: %%a
            echo PID: %%a >> %REPORT_FILE%
            tasklist /fi "pid eq %%a" /fo table /nh 2>nul
            tasklist /fi "pid eq %%a" /fo table /nh >> %REPORT_FILE% 2>&1
        )
    )
) else (
    echo   [✓] 端口5173可用
    echo 端口5173: 可用 >> %REPORT_FILE%
)

echo [CHECK] 防火墙状态:
netsh advfirewall show allprofiles state >nul 2>&1
if errorlevel 1 (
    echo   [!] 无法检查防火墙状态
    echo 防火墙: 无法检查 >> %REPORT_FILE%
) else (
    echo   [✓] 防火墙检查完成
    echo 防火墙状态: >> %REPORT_FILE%
    netsh advfirewall show allprofiles state >> %REPORT_FILE% 2>&1
)

:: 系统资源
echo.
echo [INFO] 检查系统资源...
echo ----------------------------------------------------------------
echo [CHECK] 磁盘空间:
for /f "tokens=3" %%a in ('dir /-c ^| find "bytes free"') do (
    set /a freespace=%%a/1024/1024
    if !freespace! lss 1000 (
        echo   [!] 磁盘空间不足: !freespace!MB
        echo 磁盘空间: !freespace!MB ^(不足^) >> %REPORT_FILE%
    ) else (
        echo   [✓] 磁盘空间充足: !freespace!MB
        echo 磁盘空间: !freespace!MB >> %REPORT_FILE%
    )
)

echo [CHECK] 内存状态:
for /f "skip=1 tokens=4" %%a in ('wmic OS get FreePhysicalMemory ^| findstr [0-9]') do (
    set /a freemem=%%a/1024
    if !freemem! lss 512 (
        echo   [!] 可用内存较少: !freemem!MB
        echo 可用内存: !freemem!MB ^(较少^) >> %REPORT_FILE%
    ) else (
        echo   [✓] 内存充足: !freemem!MB
        echo 可用内存: !freemem!MB >> %REPORT_FILE%
    )
)

:: 测试命令
if exist "frontend" (
    echo.
    echo [INFO] 测试关键命令...
    echo ----------------------------------------------------------------
    pushd frontend
    
    echo [TEST] npm run dev --help:
    npm run dev -- --help >nul 2>&1
    if errorlevel 1 (
        echo   [✗] npm run dev命令失败
        echo npm run dev: 失败 >> ..\%REPORT_FILE%
    ) else (
        echo   [✓] npm run dev命令可用
        echo npm run dev: 可用 >> ..\%REPORT_FILE%
    )
    
    echo [TEST] npx vite --version:
    npx vite --version >nul 2>&1
    if errorlevel 1 (
        echo   [✗] Vite命令失败
        echo Vite命令: 失败 >> ..\%REPORT_FILE%
    ) else (
        echo   [✓] Vite命令正常
        echo Vite版本: >> ..\%REPORT_FILE%
        npx vite --version >> ..\%REPORT_FILE% 2>&1
    )
    
    popd
)

:: 生成修复建议
echo.
echo [INFO] 生成修复建议...
echo ================================================================
echo.
echo 修复建议: >> %REPORT_FILE%
echo. >> %REPORT_FILE%

echo 1. 基础环境修复:
echo    - 确保以管理员身份运行脚本
echo    - 检查Node.js版本是否为18+
echo    - 确保在项目根目录运行
echo.
echo 2. 依赖问题修复:
echo    cd frontend
echo    npm cache clean --force
echo    rmdir /s /q node_modules
echo    npm install
echo.
echo 3. 端口问题修复:
echo    - 使用任务管理器结束占用端口的进程
echo    - 或使用备用端口启动: npm run dev -- --port 5174
echo.
echo 4. Windows 11特定修复:
echo    - 检查Windows Defender防火墙设置
echo    - 确保PowerShell执行策略允许脚本运行
echo    - 尝试使用PowerShell版本: .\start_frontend_win11.ps1
echo.

echo 1. 基础环境修复: >> %REPORT_FILE%
echo    - 确保以管理员身份运行脚本 >> %REPORT_FILE%
echo    - 检查Node.js版本是否为18+ >> %REPORT_FILE%
echo    - 确保在项目根目录运行 >> %REPORT_FILE%
echo. >> %REPORT_FILE%
echo 2. 依赖问题修复: >> %REPORT_FILE%
echo    cd frontend >> %REPORT_FILE%
echo    npm cache clean --force >> %REPORT_FILE%
echo    rmdir /s /q node_modules >> %REPORT_FILE%
echo    npm install >> %REPORT_FILE%
echo. >> %REPORT_FILE%
echo 3. 端口问题修复: >> %REPORT_FILE%
echo    - 使用任务管理器结束占用端口的进程 >> %REPORT_FILE%
echo    - 或使用备用端口启动: npm run dev -- --port 5174 >> %REPORT_FILE%
echo. >> %REPORT_FILE%
echo 4. Windows 11特定修复: >> %REPORT_FILE%
echo    - 检查Windows Defender防火墙设置 >> %REPORT_FILE%
echo    - 确保PowerShell执行策略允许脚本运行 >> %REPORT_FILE%
echo    - 尝试使用PowerShell版本: .\start_frontend_win11.ps1 >> %REPORT_FILE%

echo [✓] 诊断完成！报告已保存到: %REPORT_FILE%
echo.
echo ================================================================

pause