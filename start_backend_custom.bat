@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 后端服务 (自定义端口)
color 0E

:: 获取端口参数
set PORT=%1
if "%PORT%"=="" set PORT=8001

echo.
echo ================================================================
echo                   启动后端服务 (端口: %PORT%)                            
echo ================================================================
echo.

:: 检查端口是否被占用
echo [INFO] 检查端口 %PORT% 是否可用...
netstat -an | findstr :%PORT% >nul
if not errorlevel 1 (
    echo [WARN] 端口 %PORT% 已被占用
    echo [INFO] 正在尝试释放端口...
    
    :: 尝试找到占用端口的进程并终止
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%PORT%') do (
        echo [INFO] 终止占用端口的进程 %%a
        taskkill /pid %%a /f >nul 2>&1
    )
    
    timeout /t 2 >nul
    
    :: 再次检查端口
    netstat -an | findstr :%PORT% >nul
    if not errorlevel 1 (
        echo [ERROR] 无法释放端口 %PORT%，请手动处理
        pause
        exit /b 1
    )
)

echo [INFO] 端口 %PORT% 可用

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python未安装或未添加到PATH环境变量
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)

:: 检查backend目录是否存在
if not exist "backend" (
    echo [ERROR] backend目录不存在
    echo 请确保在项目根目录运行此脚本
    pause
    exit /b 1
)

:: 检查main.py是否存在
if not exist "backend\main.py" (
    echo [ERROR] backend\main.py文件不存在
    echo 请检查后端代码是否完整
    pause
    exit /b 1
)

echo [INFO] 检查Python环境...
python --version

echo [INFO] 检查依赖包...
cd backend

:: 检查是否有requirements.txt
if exist "requirements.txt" (
    echo [INFO] 发现requirements.txt，检查依赖...
    pip list | findstr "fastapi" >nul
    if errorlevel 1 (
        echo [WARN] FastAPI未安装，正在安装依赖...
        pip install -r requirements.txt
    )
) else (
    echo [WARN] 未找到requirements.txt，尝试安装基础依赖...
    pip install fastapi uvicorn sqlalchemy
)

echo.
echo [INFO] 启动FastAPI服务器 (端口: %PORT%)...
echo [INFO] 服务地址: http://localhost:%PORT%
echo [INFO] API文档: http://localhost:%PORT%/docs
echo [INFO] 按 Ctrl+C 停止服务
echo.

:: 启动服务器
python -m uvicorn main:app --reload --host 0.0.0.0 --port %PORT%

:: 如果服务器停止，返回上级目录
cd ..
echo.
echo [INFO] 后端服务已停止 (端口: %PORT%)
pause