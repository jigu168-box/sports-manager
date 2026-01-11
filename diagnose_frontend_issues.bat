@echo off
chcp 65001 >nul
title 前端启动问题诊断
color 0E

echo.
echo ================================================================
echo                    前端启动问题诊断                          
echo ================================================================
echo.

:: 检查基本环境
echo [INFO] 检查基本环境...
echo ----------------------------------------------------------------

echo [CHECK] Node.js安装状态:
node --version >nul 2>&1
if errorlevel 1 (
    echo   [✗] Node.js未安装或未添加到PATH
    echo   [FIX] 请安装Node.js 16+版本
) else (
    node --version
    echo   [✓] Node.js已安装
)

echo [CHECK] npm状态:
npm --version >nul 2>&1
if errorlevel 1 (
    echo   [✗] npm不可用
    echo   [FIX] 请重新安装Node.js
) else (
    npm --version
    echo   [✓] npm可用
)

echo [CHECK] 项目结构:
if exist "frontend" (
    echo   [✓] frontend目录存在
) else (
    echo   [✗] frontend目录不存在
    echo   [FIX] 请确保在项目根目录运行
)

if exist "frontend\package.json" (
    echo   [✓] package.json存在
) else (
    echo   [✗] package.json不存在
    echo   [FIX] 请检查前端代码完整性
)

:: 检查依赖
echo.
echo [INFO] 检查依赖状态...
echo ----------------------------------------------------------------

cd frontend 2>nul
if errorlevel 1 (
    echo   [✗] 无法进入frontend目录
    pause
    exit /b 1
)

if exist "node_modules" (
    echo   [✓] node_modules存在
    
    echo [CHECK] 关键依赖:
    npm list react >nul 2>&1
    if errorlevel 1 (
        echo   [✗] React依赖有问题
        echo   [FIX] 运行: npm install
    ) else (
        echo   [✓] React依赖正常
    )
    
    npm list vite >nul 2>&1
    if errorlevel 1 (
        echo   [✗] Vite依赖有问题
        echo   [FIX] 运行: npm install
    ) else (
        echo   [✓] Vite依赖正常
    )
) else (
    echo   [✗] node_modules不存在
    echo   [FIX] 运行: npm install
)

:: 检查端口
echo.
echo [INFO] 检查端口状态...
echo ----------------------------------------------------------------

echo [CHECK] 端口5173占用情况:
netstat -an | findstr :5173 >nul
if not errorlevel 1 (
    echo   [!] 端口5173已被占用
    echo   [INFO] 占用进程:
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
        echo     PID: %%a
        tasklist /fi "pid eq %%a" /fo table /nh 2>nul
    )
    echo   [FIX] 可以终止占用进程或使用其他端口
) else (
    echo   [✓] 端口5173可用
)

:: 检查脚本
echo.
echo [INFO] 检查启动脚本...
echo ----------------------------------------------------------------

echo [CHECK] package.json scripts:
if exist "package.json" (
    findstr "dev" package.json >nul
    if errorlevel 1 (
        echo   [✗] 未找到dev脚本
        echo   [FIX] 检查package.json中的scripts配置
    ) else (
        echo   [✓] dev脚本存在
        echo   [INFO] 脚本内容:
        findstr "dev" package.json
    )
) else (
    echo   [✗] package.json不存在
)

:: 测试Vite命令
echo.
echo [INFO] 测试Vite命令...
echo ----------------------------------------------------------------

echo [TEST] 测试vite --version:
npx vite --version >nul 2>&1
if errorlevel 1 (
    echo   [✗] Vite命令失败
    echo   [FIX] 重新安装依赖: npm install
) else (
    npx vite --version
    echo   [✓] Vite命令正常
)

echo [TEST] 测试npm run dev --help:
npm run dev -- --help >nul 2>&1
if errorlevel 1 (
    echo   [✗] npm run dev命令有问题
    echo   [FIX] 检查package.json和依赖
) else (
    echo   [✓] npm run dev命令可用
)

:: 系统资源检查
echo.
echo [INFO] 系统资源检查...
echo ----------------------------------------------------------------

echo [CHECK] 磁盘空间:
for /f "tokens=3" %%a in ('dir /-c ^| find "bytes free"') do (
    set /a freespace=%%a/1024/1024
    if !freespace! lss 1000 (
        echo   [!] 磁盘空间不足: !freespace!MB
        echo   [FIX] 清理磁盘空间
    ) else (
        echo   [✓] 磁盘空间充足: !freespace!MB
    )
)

echo [CHECK] 内存使用:
for /f "skip=1 tokens=4" %%a in ('wmic OS get FreePhysicalMemory ^| findstr [0-9]') do (
    set /a freemem=%%a/1024
    if !freemem! lss 512 (
        echo   [!] 可用内存较少: !freemem!MB
        echo   [FIX] 关闭不必要的程序
    ) else (
        echo   [✓] 内存充足: !freemem!MB
    )
)

:: 生成诊断报告
echo.
echo [INFO] 生成诊断报告...
echo ----------------------------------------------------------------

echo 前端启动问题诊断报告 > ..\frontend_diagnosis.txt
echo 诊断时间: %date% %time% >> ..\frontend_diagnosis.txt
echo. >> ..\frontend_diagnosis.txt
echo Node.js版本: >> ..\frontend_diagnosis.txt
node --version >> ..\frontend_diagnosis.txt 2>&1
echo. >> ..\frontend_diagnosis.txt
echo npm版本: >> ..\frontend_diagnosis.txt
npm --version >> ..\frontend_diagnosis.txt 2>&1
echo. >> ..\frontend_diagnosis.txt
echo Vite版本: >> ..\frontend_diagnosis.txt
npx vite --version >> ..\frontend_diagnosis.txt 2>&1
echo. >> ..\frontend_diagnosis.txt
echo 端口占用情况: >> ..\frontend_diagnosis.txt
netstat -an | findstr :5173 >> ..\frontend_diagnosis.txt 2>&1

cd ..

echo [✓] 诊断报告已生成: frontend_diagnosis.txt

:: 提供修复建议
echo.
echo [INFO] 常见问题修复建议...
echo ================================================================
echo.
echo 1. 如果依赖有问题:
echo    cd frontend
echo    npm cache clean --force
echo    rmdir /s node_modules
echo    npm install
echo.
echo 2. 如果端口被占用:
echo    使用端口管理器释放端口5173
echo    或使用自定义端口启动
echo.
echo 3. 如果Vite启动失败:
echo    检查Node.js版本是否兼容
echo    确保package.json配置正确
echo.
echo 4. 如果内存不足:
echo    关闭其他程序释放内存
echo    重启计算机
echo.
echo ================================================================

pause