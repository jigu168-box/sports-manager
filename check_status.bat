@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 服务状态检查
color 0A

echo.
echo ================================================================
echo                      服务状态检查                            
echo ================================================================
echo.

:: 检查后端服务状态
echo [INFO] 检查后端服务状态...
echo ────────────────────────────────────────────────────────────────

:: 检查Python进程
set backend_running=0
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo table /nh 2^>nul') do (
    tasklist /fi "pid eq %%i" /fo list | findstr /i uvicorn >nul
    if not errorlevel 1 (
        echo [✓] 后端服务正在运行 (PID: %%i)
        set backend_running=1
    )
)

if %backend_running%==0 (
    echo [✗] 后端服务未运行
)

:: 检查后端端口
echo [INFO] 检查后端端口 8000...
netstat -an | findstr :8000 >nul
if not errorlevel 1 (
    echo [✓] 端口 8000 正在监听
) else (
    echo [✗] 端口 8000 未被占用
)

:: 尝试访问后端API
echo [INFO] 测试后端API连接...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8000/docs' -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '[✓] 后端API响应正常' } else { Write-Host '[✗] 后端API响应异常' } } catch { Write-Host '[✗] 无法连接到后端API' }"

echo.
echo [INFO] 检查前端服务状态...
echo ────────────────────────────────────────────────────────────────

:: 检查Node.js进程
set frontend_running=0
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq node.exe" /fo table /nh 2^>nul') do (
    echo [✓] 前端服务正在运行 (PID: %%i)
    set frontend_running=1
)

if %frontend_running%==0 (
    echo [✗] 前端服务未运行
)

:: 检查前端端口
echo [INFO] 检查前端端口 3000...
netstat -an | findstr :3000 >nul
if not errorlevel 1 (
    echo [✓] 端口 3000 正在监听
) else (
    echo [✗] 端口 3000 未被占用
)

:: 尝试访问前端页面
echo [INFO] 测试前端页面连接...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:3000' -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '[✓] 前端页面响应正常' } else { Write-Host '[✗] 前端页面响应异常' } } catch { Write-Host '[✗] 无法连接到前端页面' }"

echo.
echo [INFO] 系统资源使用情况...
echo ────────────────────────────────────────────────────────────────

:: 显示内存使用情况
echo [INFO] 内存使用情况:
wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /format:list | findstr "="

:: 显示CPU使用情况
echo [INFO] CPU使用情况:
wmic cpu get loadpercentage /value | findstr "="

echo.
echo [INFO] 端口占用情况...
echo ────────────────────────────────────────────────────────────────
netstat -an | findstr ":8000\|:3000"

echo.
echo [INFO] 状态检查完成
echo ================================================================