@echo off
chcp 65001 >nul
REM ========================================
REM 开发环境检查脚本
REM ========================================

echo.
echo ========================================
echo   开发环境检查
echo ========================================
echo.

REM 检查Python
echo [检查] Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Python 未安装或不在PATH中
    echo     请安装 Python 3.8+ 并添加到PATH
) else (
    for /f "tokens=*" %%i in ('python --version') do echo [✓] %%i
)

REM 检查Node.js
echo [检查] Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Node.js 未安装或不在PATH中
    echo     请安装 Node.js 16+ 并添加到PATH
) else (
    for /f "tokens=*" %%i in ('node --version') do echo [✓] Node.js %%i
)

REM 检查npm
echo [检查] npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [✗] npm 未安装或不在PATH中
) else (
    for /f "tokens=*" %%i in ('npm --version') do echo [✓] npm %%i
)

echo.

REM 检查项目目录
echo [检查] 项目目录...
if exist "sports-api" (
    echo [✓] sports-api 目录存在
) else (
    echo [✗] sports-api 目录不存在
)

if exist "sports-web" (
    echo [✓] sports-web 目录存在
) else (
    echo [✗] sports-web 目录不存在
)

REM 检查数据库文件
if exist "sports_teaching.db" (
    echo [✓] 数据库文件存在
) else (
    echo [!] 数据库文件不存在（首次运行时会自动创建）
)

echo.

REM 检查依赖
echo [检查] 依赖安装状态...
if exist "sports-web\node_modules" (
    echo [✓] 前端依赖已安装
) else (
    echo [!] 前端依赖未安装，运行 start_dev.bat 时会自动安装
)

if exist "sports-api\requirements.txt" (
    echo [✓] 后端依赖配置文件存在
    echo [!] 请确保已运行: cd sports-api ^&^& pip install -r requirements.txt
) else (
    echo [!] 后端依赖配置文件不存在
)

echo.
echo ========================================
echo   检查完成
echo ========================================
echo.
echo 如果所有检查都通过，可以运行 start_dev.bat 启动开发环境
echo.
pause