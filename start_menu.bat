@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 启动菜单
color 0A

:MENU
cls
echo.
echo ================================================================
echo                    体育教学辅助系统启动菜单                    
echo ================================================================
echo.
echo   [1] 启动后端服务 (FastAPI - 默认端口8001)                    
echo   [2] 启动前端服务 (Vite - 默认端口5173)                       
echo   [3] 同时启动前后端                                           
echo   [4] 重启后端服务                                             
echo   [5] 重启前端服务                                             
echo   [6] 重启全部服务                                             
echo   [7] 停止所有服务                                             
echo   [8] 查看服务状态                                             
echo   [9] 系统健康检查                                             
echo   [W] Windows 11 前端启动 (推荐)                              
echo   [D] 前端启动诊断                                            
echo   [A] 自定义端口启动后端                                       
echo   [B] 自定义端口启动前端                                       
echo   [C] 端口管理器                                               
echo   [S] 智能启动 (自动检测端口)                                  
echo   [E] 增强菜单 (更多选项)                                     
echo   [0] 退出                                                     
echo.
echo ================================================================
echo.
set /p choice=请选择操作 (0-9, A-E, W, D, S): 

if "%choice%"=="1" goto START_BACKEND
if "%choice%"=="2" goto START_FRONTEND
if "%choice%"=="3" goto START_ALL
if "%choice%"=="4" goto RESTART_BACKEND
if "%choice%"=="5" goto RESTART_FRONTEND
if "%choice%"=="6" goto RESTART_ALL
if "%choice%"=="7" goto STOP_ALL
if "%choice%"=="8" goto CHECK_STATUS
if "%choice%"=="9" goto HEALTH_CHECK
if /i "%choice%"=="W" goto WINDOWS11_FRONTEND
if /i "%choice%"=="D" goto DIAGNOSE_FRONTEND
if /i "%choice%"=="A" goto CUSTOM_BACKEND_PORT
if /i "%choice%"=="B" goto CUSTOM_FRONTEND_PORT
if /i "%choice%"=="C" goto PORT_MANAGER
if /i "%choice%"=="S" goto SMART_START
if /i "%choice%"=="E" goto ENHANCED_MENU
if "%choice%"=="0" goto EXIT

echo 无效选择，请重新输入...
timeout /t 2 >nul
goto MENU

:START_BACKEND
echo.
echo [INFO] 启动后端服务...
call start_backend.bat
goto MENU

:START_FRONTEND
echo.
echo [INFO] 启动前端服务...
call start_frontend.bat
goto MENU

:START_ALL
echo.
echo [INFO] 同时启动前后端服务...
call start_all.bat
goto MENU

:RESTART_BACKEND
echo.
echo [INFO] 重启后端服务...
call restart_backend.bat
goto MENU

:RESTART_FRONTEND
echo.
echo [INFO] 重启前端服务...
call restart_frontend.bat
goto MENU

:RESTART_ALL
echo.
echo [INFO] 重启全部服务...
call restart_all.bat
goto MENU

:STOP_ALL
echo.
echo [INFO] 停止所有服务...
call stop_all.bat
goto MENU

:CHECK_STATUS
echo.
echo [INFO] 检查服务状态...
call check_status.bat
pause
goto MENU

:HEALTH_CHECK
echo.
echo [INFO] 系统健康检查...
call health_check.bat
pause
goto MENU

:SMART_START
echo.
echo [INFO] 启动智能启动系统...
call smart_start.bat
goto MENU

:PORT_MANAGER
echo.
echo [INFO] 打开端口管理器...
call port_manager.bat
goto MENU

:CUSTOM_BACKEND_PORT
echo.
echo [INFO] 自定义端口启动后端服务...
set /p backend_port=请输入后端端口号 (默认8000): 
if "%backend_port%"=="" set backend_port=8000
call start_backend_custom.bat %backend_port%
goto MENU

:CUSTOM_FRONTEND_PORT
echo.
echo [INFO] 自定义端口启动前端服务...
set /p frontend_port=请输入前端端口号 (默认3000): 
if "%frontend_port%"=="" set frontend_port=3000
call start_frontend_custom.bat %frontend_port%
goto MENU

:WINDOWS11_FRONTEND
echo.
echo [INFO] Windows 11 前端启动 (推荐)...
if exist "start_frontend_simple_win11.bat" (
    call start_frontend_simple_win11.bat
) else (
    echo [ERROR] Windows 11 启动脚本不存在
    echo [INFO] 正在创建启动脚本...
    echo [INFO] 请稍候...
    timeout /t 2 >nul
    echo [INFO] 请使用增强菜单 (选项 E) 获取完整功能
    pause
)
goto MENU

:DIAGNOSE_FRONTEND
echo.
echo [INFO] 前端启动诊断...
if exist "diagnose_frontend_win11.bat" (
    call diagnose_frontend_win11.bat
) else if exist "diagnose_frontend_issues.bat" (
    call diagnose_frontend_issues.bat
) else (
    echo [INFO] 执行基础诊断...
    echo ----------------------------------------------------------------
    echo [CHECK] Node.js状态:
    node --version >nul 2>&1
    if errorlevel 1 (
        echo   [✗] Node.js未安装
    ) else (
        node --version
        echo   [✓] Node.js正常
    )
    
    echo [CHECK] 前端目录:
    if exist "frontend" (
        echo   [✓] frontend目录存在
    ) else (
        echo   [✗] frontend目录不存在
    )
    
    echo [CHECK] 端口5173:
    netstat -an | findstr ":5173" >nul 2>&1
    if not errorlevel 1 (
        echo   [!] 端口5173被占用
    ) else (
        echo   [✓] 端口5173可用
    )
    echo ----------------------------------------------------------------
    pause
)
goto MENU

:ENHANCED_MENU
echo.
echo [INFO] 启动增强菜单...
if exist "start_menu_enhanced.bat" (
    call start_menu_enhanced.bat
) else (
    echo [ERROR] 增强菜单不存在
    echo [INFO] 请使用当前菜单的基础功能
    pause
)
goto MENU

:EXIT
echo.
echo 感谢使用体育教学辅助系统！
timeout /t 2 >nul
exit