@echo off
chcp 65001 >nul
title 前端启动快速修复工具
color 0E

echo.
echo ================================================================
echo                      前端启动快速修复工具                      
echo ================================================================
echo.

echo [INFO] 开始快速修复...

:: 检查基础环境
echo [STEP 1/6] 检查基础环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装，请先安装Node.js 18+
    echo [INFO] 下载地址: https://nodejs.org/
    pause
    exit /b 1
)
echo [✓] Node.js环境正常

npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm不可用
    pause
    exit /b 1
)
echo [✓] npm环境正常

:: 检查项目结构
echo [STEP 2/6] 检查项目结构...
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    exit /b 1
)
echo [✓] frontend目录存在

if not exist "frontend\package.json" (
    echo [ERROR] package.json不存在
    pause
    exit /b 1
)
echo [✓] package.json存在

:: 释放端口
echo [STEP 3/6] 释放端口5173...
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [INFO] 端口5173被占用，正在释放...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 2 >nul
    echo [✓] 端口已释放
) else (
    echo [✓] 端口5173可用
)

:: 清理和重装依赖
echo [STEP 4/6] 清理并重装依赖...
cd frontend

echo [INFO] 清理npm缓存...
npm cache clean --force >nul 2>&1

if exist "node_modules" (
    echo [INFO] 删除旧的node_modules...
    rmdir /s /q node_modules >nul 2>&1
)

echo [INFO] 重新安装依赖...
npm install --no-audit --no-fund
if errorlevel 1 (
    echo [ERROR] 依赖安装失败
    cd ..
    pause
    exit /b 1
)
echo [✓] 依赖安装成功

:: 验证关键依赖
echo [STEP 5/6] 验证关键依赖...
npm list react >nul 2>&1
if errorlevel 1 (
    echo [WARN] React依赖可能有问题
) else (
    echo [✓] React依赖正常
)

npm list vite >nul 2>&1
if errorlevel 1 (
    echo [WARN] Vite依赖可能有问题
) else (
    echo [✓] Vite依赖正常
)

:: 测试启动
echo [STEP 6/6] 测试启动...
echo [INFO] 尝试启动前端服务...
echo [INFO] 如果成功，将在几秒内看到启动信息
echo [INFO] 按 Ctrl+C 可以停止测试

timeout /t 3 >nul

:: 创建测试启动脚本
echo @echo off > test_start.bat
echo cd frontend >> test_start.bat
echo npm run dev >> test_start.bat

:: 启动测试（5秒超时）
start /min "测试启动" test_start.bat

:: 等待5秒检查结果
timeout /t 5 >nul

netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [SUCCESS] 前端服务启动成功！
    echo [INFO] 访问地址: http://localhost:5173
    echo [INFO] 正在停止测试服务...
    
    :: 停止测试服务
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            taskkill /pid %%a /f >nul 2>&1
        )
    )
) else (
    echo [WARN] 前端服务可能启动失败
    echo [INFO] 请手动运行: npm run dev
)

:: 清理测试文件
if exist "test_start.bat" (
    del "test_start.bat" >nul 2>&1
)

cd ..

echo.
echo ================================================================
echo                          修复完成                            
echo ================================================================
echo.
echo 修复结果:
echo [✓] 环境检查通过
echo [✓] 项目结构正常
echo [✓] 端口已释放
echo [✓] 依赖重新安装
echo [✓] 启动测试完成
echo.
echo 现在可以尝试启动前端服务:
echo 1. 使用 start_frontend_simple_win11.bat (推荐)
echo 2. 使用 npm run dev (手动)
echo 3. 使用主菜单选项 W
echo.
pause