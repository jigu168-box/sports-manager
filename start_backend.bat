@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 后端服务
color 0E

echo.
echo ================================================================
echo                      启动后端服务                            
echo ================================================================
echo.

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
echo [INFO] 启动FastAPI服务器...
echo [INFO] 服务地址: http://localhost:8001
echo [INFO] API文档: http://localhost:8001/docs
echo [INFO] 按 Ctrl+C 停止服务
echo.

:: 启动服务器
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001

:: 如果服务器停止，返回上级目录
cd ..
echo.
echo [INFO] 后端服务已停止
pause