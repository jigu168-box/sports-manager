@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 重启后端
color 0C

echo.
echo ================================================================
echo                      重启后端服务                            
echo ================================================================
echo.

echo [INFO] 正在停止后端服务...

:: 查找并终止Python进程（uvicorn）
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo table /nh ^| findstr uvicorn') do (
    echo [INFO] 终止进程 %%i
    taskkill /pid %%i /f >nul 2>&1
)

:: 也尝试终止可能的Python进程
taskkill /f /im python.exe >nul 2>&1

echo [INFO] 等待进程完全停止...
timeout /t 3 >nul

:: 清理Python缓存
echo [INFO] 清理Python缓存...
if exist "backend\__pycache__" (
    rmdir /s /q "backend\__pycache__" >nul 2>&1
    echo [INFO] 已清理backend缓存
)

if exist "__pycache__" (
    rmdir /s /q "__pycache__" >nul 2>&1
    echo [INFO] 已清理根目录缓存
)

:: 查找并删除.pyc文件
for /r backend %%f in (*.pyc) do (
    del "%%f" >nul 2>&1
)

echo [INFO] 缓存清理完成

:: 重新启动后端服务
echo [INFO] 重新启动后端服务...
echo.

call start_backend.bat