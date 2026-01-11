@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 全服务启动
color 0D

echo.
echo ================================================================
echo                    同时启动前后端服务                        
echo ================================================================
echo.

:: 检查环境
echo [INFO] 检查运行环境...

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python未安装
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js未安装
    pause
    exit /b 1
)

if not exist "backend" (
    echo [ERROR] backend目录不存在
    pause
    exit /b 1
)

if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    exit /b 1
)

echo [INFO] 环境检查通过

:: 启动后端服务（在新窗口中）
echo [INFO] 启动后端服务...
start "后端服务 - FastAPI" cmd /c "start_backend.bat"

:: 等待后端启动
echo [INFO] 等待后端服务启动...
timeout /t 5 >nul

:: 检查后端是否启动成功
echo [INFO] 检查后端服务状态...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8000/docs' -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '[INFO] 后端服务启动成功' } else { Write-Host '[WARN] 后端服务可能未完全启动' } } catch { Write-Host '[WARN] 后端服务检查失败，但可能正在启动中' }"

:: 启动前端服务（在新窗口中）
echo [INFO] 启动前端服务...
start "前端服务 - React" cmd /c "start_frontend.bat"

echo.
echo ================================================================
echo                      服务启动完成                            
echo ================================================================
echo   后端服务: http://localhost:8000                             
echo   API文档:  http://localhost:8000/docs                       
echo   前端服务: http://localhost:3000                             
echo.
echo   两个服务窗口已打开，请不要关闭它们                          
echo   如需停止服务，请在对应窗口按 Ctrl+C                        
echo ================================================================
echo.

pause