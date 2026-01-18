@echo off
chcp 65001 >nul
REM ========================================
REM 体测系统开发环境停止脚本
REM 停止前端和后端服务
REM ========================================

echo.
echo ========================================
echo   停止体测系统开发环境
echo ========================================
echo.

echo [提示] 正在停止服务...

REM 停止uvicorn进程（后端）
taskkill /f /im python.exe /fi "WINDOWTITLE eq 体测系统-后端服务*" >nul 2>&1
if not errorlevel 1 (
    echo [✓] 后端服务已停止
) else (
    echo [提示] 未找到后端服务进程
)

REM 停止node进程（前端）
taskkill /f /im node.exe /fi "WINDOWTITLE eq 体测系统-前端服务*" >nul 2>&1
if not errorlevel 1 (
    echo [✓] 前端服务已停止
) else (
    echo [提示] 未找到前端服务进程
)

REM 强制停止可能残留的进程
echo [提示] 检查残留进程...

REM 停止所有uvicorn进程
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo csv ^| findstr uvicorn') do (
    taskkill /f /pid %%i >nul 2>&1
    echo [✓] 清理Python进程 %%i
)

REM 停止所有vite相关的node进程
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq node.exe" /fo csv ^| findstr vite') do (
    taskkill /f /pid %%i >nul 2>&1
    echo [✓] 清理Node进程 %%i
)

echo.
echo ========================================
echo   开发环境已停止
echo ========================================
echo.
pause