@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 系统健康检查
color 0A

echo.
echo ================================================================
echo                    系统健康检查                              
echo ================================================================
echo.

:: 检查运行环境
echo [INFO] 检查运行环境...
echo ────────────────────────────────────────────────────────────────

:: 检查Python
echo [INFO] Python环境检查:
python --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Python未安装或未添加到PATH
) else (
    python --version
    echo [✓] Python环境正常
)

:: 检查Node.js
echo [INFO] Node.js环境检查:
node --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Node.js未安装或未添加到PATH
) else (
    node --version
    npm --version
    echo [✓] Node.js环境正常
)

echo.
echo [INFO] 检查项目文件结构...
echo ────────────────────────────────────────────────────────────────

:: 检查关键目录和文件
if exist "backend" (
    echo [✓] backend目录存在
) else (
    echo [✗] backend目录不存在
)

if exist "frontend" (
    echo [✓] frontend目录存在
) else (
    echo [✗] frontend目录不存在
)

if exist "backend\main.py" (
    echo [✓] backend\main.py存在
) else (
    echo [✗] backend\main.py不存在
)

if exist "frontend\package.json" (
    echo [✓] frontend\package.json存在
) else (
    echo [✗] frontend\package.json不存在
)

if exist "sports_teaching.db" (
    echo [✓] 数据库文件存在
) else (
    echo [✗] 数据库文件不存在
)

echo.
echo [INFO] 检查依赖包...
echo ────────────────────────────────────────────────────────────────

:: 检查Python依赖
echo [INFO] Python依赖检查:
cd backend >nul 2>&1
if exist "requirements.txt" (
    echo [✓] requirements.txt存在
    pip list | findstr "fastapi" >nul
    if errorlevel 1 (
        echo [✗] FastAPI未安装
    ) else (
        echo [✓] FastAPI已安装
    )
    
    pip list | findstr "uvicorn" >nul
    if errorlevel 1 (
        echo [✗] Uvicorn未安装
    ) else (
        echo [✓] Uvicorn已安装
    )
    
    pip list | findstr "sqlalchemy" >nul
    if errorlevel 1 (
        echo [✗] SQLAlchemy未安装
    ) else (
        echo [✓] SQLAlchemy已安装
    )
) else (
    echo [✗] requirements.txt不存在
)
cd .. >nul 2>&1

:: 检查Node.js依赖
echo [INFO] Node.js依赖检查:
cd frontend >nul 2>&1
if exist "node_modules" (
    echo [✓] node_modules存在
    if exist "node_modules\react" (
        echo [✓] React已安装
    ) else (
        echo [✗] React未安装
    )
) else (
    echo [✗] node_modules不存在，需要运行 npm install
)
cd .. >nul 2>&1

echo.
echo [INFO] 检查数据库连接...
echo ────────────────────────────────────────────────────────────────

:: 尝试连接数据库
if exist "sports_teaching.db" (
    echo [INFO] 数据库文件大小:
    for %%A in (sports_teaching.db) do echo %%~zA bytes
    
    :: 使用Python检查数据库连接
    python -c "import sqlite3; conn = sqlite3.connect('sports_teaching.db'); print('[✓] 数据库连接正常'); conn.close()" 2>nul
    if errorlevel 1 (
        echo [✗] 数据库连接失败
    )
) else (
    echo [✗] 数据库文件不存在
)

echo.
echo [INFO] 检查网络连接...
echo ────────────────────────────────────────────────────────────────

:: 检查本地回环
ping -n 1 127.0.0.1 >nul
if errorlevel 1 (
    echo [✗] 本地回环连接失败
) else (
    echo [✓] 本地回环连接正常
)

:: 检查常用端口是否被占用
echo [INFO] 检查端口占用情况:
netstat -an | findstr :8000 >nul
if not errorlevel 1 (
    echo [!] 端口 8000 已被占用
) else (
    echo [✓] 端口 8000 可用
)

netstat -an | findstr :3000 >nul
if not errorlevel 1 (
    echo [!] 端口 3000 已被占用
) else (
    echo [✓] 端口 3000 可用
)

echo.
echo [INFO] 系统性能检查...
echo ────────────────────────────────────────────────────────────────

:: 检查磁盘空间
echo [INFO] 磁盘空间:
for /f "tokens=3" %%a in ('dir /-c ^| find "bytes free"') do echo 可用空间: %%a bytes

:: 检查内存使用
echo [INFO] 内存使用:
for /f "skip=1 tokens=4" %%a in ('wmic OS get FreePhysicalMemory ^| findstr [0-9]') do (
    set /a freemem=%%a/1024
    echo 可用内存: !freemem! MB
)

echo.
echo [INFO] 生成健康检查报告...
echo ────────────────────────────────────────────────────────────────

:: 生成简单的健康检查报告
echo 体育教学辅助系统健康检查报告 > health_report.txt
echo 检查时间: %date% %time% >> health_report.txt
echo. >> health_report.txt
echo 环境检查: >> health_report.txt
python --version >> health_report.txt 2>&1
node --version >> health_report.txt 2>&1
echo. >> health_report.txt
echo 文件结构检查完成 >> health_report.txt
echo 依赖包检查完成 >> health_report.txt
echo 数据库检查完成 >> health_report.txt
echo 网络检查完成 >> health_report.txt

echo [✓] 健康检查报告已生成: health_report.txt

echo.
echo [INFO] 健康检查完成
echo ================================================================