@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title 体育教学辅助系统 - 增强启动菜单 (Windows 11)
color 0A

:MENU
cls
echo.
echo ================================================================
echo                体育教学辅助系统增强启动菜单                    
echo                      (Windows 11 优化版)                      
echo ================================================================
echo.
echo   【基础服务】
echo   [1] 启动后端服务 (FastAPI - 默认端口8001)                    
echo   [2] 启动前端服务 (标准版)                                    
echo   [3] 同时启动前后端                                           
echo.
echo   【Windows 11 前端启动】
echo   [F1] 前端启动 - 简化版 (推荐)                               
echo   [F2] 前端启动 - PowerShell版                                
echo   [F3] 前端启动 - 增强版                                      
echo   [F4] 前端启动 - 监控版                                      
echo.
echo   【服务管理】
echo   [4] 重启后端服务                                             
echo   [5] 重启前端服务                                             
echo   [6] 重启全部服务                                             
echo   [7] 停止所有服务                                             
echo.
echo   【状态检查】
echo   [8] 查看服务状态                                             
echo   [9] 系统健康检查                                             
echo   [D1] 前端启动诊断 (Windows 11)                              
echo   [D2] 前端启动诊断 (通用版)                                  
echo.
echo   【高级功能】
echo   [A] 自定义端口启动后端                                       
echo   [B] 自定义端口启动前端                                       
echo   [C] 端口管理器                                               
echo   [S] 智能启动 (自动检测端口)                                  
echo.
echo   【故障排除】
echo   [T1] 清理前端依赖并重新安装                                 
echo   [T2] 强制释放端口5173                                       
echo   [T3] 检查Node.js环境                                        
echo   [T4] 生成完整诊断报告                                       
echo.
echo   [0] 退出                                                     
echo.
echo ================================================================
echo.
set /p choice=请选择操作: 

:: 基础服务
if "%choice%"=="1" goto START_BACKEND
if "%choice%"=="2" goto START_FRONTEND_STANDARD
if "%choice%"=="3" goto START_ALL

:: Windows 11 前端启动
if /i "%choice%"=="F1" goto START_FRONTEND_WIN11_SIMPLE
if /i "%choice%"=="F2" goto START_FRONTEND_WIN11_PS
if /i "%choice%"=="F3" goto START_FRONTEND_WIN11_ENHANCED
if /i "%choice%"=="F4" goto START_FRONTEND_MONITORED

:: 服务管理
if "%choice%"=="4" goto RESTART_BACKEND
if "%choice%"=="5" goto RESTART_FRONTEND
if "%choice%"=="6" goto RESTART_ALL
if "%choice%"=="7" goto STOP_ALL

:: 状态检查
if "%choice%"=="8" goto CHECK_STATUS
if "%choice%"=="9" goto HEALTH_CHECK
if /i "%choice%"=="D1" goto DIAGNOSE_FRONTEND_WIN11
if /i "%choice%"=="D2" goto DIAGNOSE_FRONTEND_GENERAL

:: 高级功能
if /i "%choice%"=="A" goto CUSTOM_BACKEND_PORT
if /i "%choice%"=="B" goto CUSTOM_FRONTEND_PORT
if /i "%choice%"=="C" goto PORT_MANAGER
if /i "%choice%"=="S" goto SMART_START

:: 故障排除
if /i "%choice%"=="T1" goto TROUBLESHOOT_CLEAN_DEPS
if /i "%choice%"=="T2" goto TROUBLESHOOT_RELEASE_PORT
if /i "%choice%"=="T3" goto TROUBLESHOOT_CHECK_NODE
if /i "%choice%"=="T4" goto TROUBLESHOOT_FULL_REPORT

if "%choice%"=="0" goto EXIT

echo 无效选择，请重新输入...
timeout /t 2 >nul
goto MENU

:: ============ 基础服务 ============
:START_BACKEND
echo.
echo [INFO] 启动后端服务...
if exist "start_backend.bat" (
    call start_backend.bat
) else (
    echo [ERROR] start_backend.bat 不存在
    pause
)
goto MENU

:START_FRONTEND_STANDARD
echo.
echo [INFO] 启动前端服务 (标准版)...
if exist "start_frontend.bat" (
    call start_frontend.bat
) else (
    echo [ERROR] start_frontend.bat 不存在
    pause
)
goto MENU

:START_ALL
echo.
echo [INFO] 同时启动前后端服务...
if exist "start_all.bat" (
    call start_all.bat
) else (
    echo [ERROR] start_all.bat 不存在
    pause
)
goto MENU

:: ============ Windows 11 前端启动 ============
:START_FRONTEND_WIN11_SIMPLE
echo.
echo [INFO] 启动前端服务 - Windows 11 简化版 (推荐)...
if exist "start_frontend_simple_win11.bat" (
    call start_frontend_simple_win11.bat
) else (
    echo [ERROR] start_frontend_simple_win11.bat 不存在
    echo [INFO] 请先运行诊断工具创建启动脚本
    pause
)
goto MENU

:START_FRONTEND_WIN11_PS
echo.
echo [INFO] 启动前端服务 - PowerShell版...
if exist "start_frontend_win11.ps1" (
    echo [INFO] 正在启动PowerShell脚本...
    powershell -ExecutionPolicy Bypass -File "start_frontend_win11.ps1"
) else (
    echo [ERROR] start_frontend_win11.ps1 不存在
    pause
)
goto MENU

:START_FRONTEND_WIN11_ENHANCED
echo.
echo [INFO] 启动前端服务 - Windows 11 增强版...
if exist "start_frontend_win11.bat" (
    call start_frontend_win11.bat
) else (
    echo [ERROR] start_frontend_win11.bat 不存在
    pause
)
goto MENU

:START_FRONTEND_MONITORED
echo.
echo [INFO] 启动前端服务 - 监控版...
if exist "start_frontend_monitored.bat" (
    call start_frontend_monitored.bat
) else (
    echo [ERROR] start_frontend_monitored.bat 不存在
    pause
)
goto MENU

:: ============ 服务管理 ============
:RESTART_BACKEND
echo.
echo [INFO] 重启后端服务...
if exist "restart_backend.bat" (
    call restart_backend.bat
) else (
    echo [ERROR] restart_backend.bat 不存在
    pause
)
goto MENU

:RESTART_FRONTEND
echo.
echo [INFO] 重启前端服务...
if exist "restart_frontend.bat" (
    call restart_frontend.bat
) else (
    echo [ERROR] restart_frontend.bat 不存在
    pause
)
goto MENU

:RESTART_ALL
echo.
echo [INFO] 重启全部服务...
if exist "restart_all.bat" (
    call restart_all.bat
) else (
    echo [ERROR] restart_all.bat 不存在
    pause
)
goto MENU

:STOP_ALL
echo.
echo [INFO] 停止所有服务...
if exist "stop_all.bat" (
    call stop_all.bat
) else (
    echo [INFO] 手动停止服务...
    echo [INFO] 停止Node.js进程...
    taskkill /f /im node.exe >nul 2>&1
    echo [INFO] 停止Python进程...
    taskkill /f /im python.exe >nul 2>&1
    echo [INFO] 服务已停止
    pause
)
goto MENU

:: ============ 状态检查 ============
:CHECK_STATUS
echo.
echo [INFO] 检查服务状态...
echo ----------------------------------------------------------------
echo [CHECK] 后端服务状态 (端口8001):
netstat -an | findstr ":8001" >nul 2>&1
if not errorlevel 1 (
    echo   [✓] 后端服务运行中
) else (
    echo   [✗] 后端服务未运行
)

echo [CHECK] 前端服务状态 (端口5173):
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo   [✓] 前端服务运行中
) else (
    echo   [✗] 前端服务未运行
)

echo [CHECK] Node.js进程:
tasklist /fi "imagename eq node.exe" 2>nul | findstr "node.exe" >nul
if not errorlevel 1 (
    echo   [✓] Node.js进程存在
) else (
    echo   [✗] Node.js进程不存在
)

echo [CHECK] Python进程:
tasklist /fi "imagename eq python.exe" 2>nul | findstr "python.exe" >nul
if not errorlevel 1 (
    echo   [✓] Python进程存在
) else (
    echo   [✗] Python进程不存在
)
echo ----------------------------------------------------------------
pause
goto MENU

:HEALTH_CHECK
echo.
echo [INFO] 系统健康检查...
if exist "health_check.bat" (
    call health_check.bat
) else (
    echo [INFO] 执行基础健康检查...
    echo ----------------------------------------------------------------
    echo [CHECK] Node.js版本:
    node --version 2>nul || echo   [✗] Node.js未安装
    echo [CHECK] npm版本:
    npm --version 2>nul || echo   [✗] npm不可用
    echo [CHECK] Python版本:
    python --version 2>nul || echo   [✗] Python未安装
    echo [CHECK] 项目结构:
    if exist "frontend" (echo   [✓] frontend目录存在) else (echo   [✗] frontend目录不存在)
    if exist "backend" (echo   [✓] backend目录存在) else (echo   [✗] backend目录不存在)
    echo ----------------------------------------------------------------
    pause
)
goto MENU

:DIAGNOSE_FRONTEND_WIN11
echo.
echo [INFO] 前端启动诊断 (Windows 11)...
if exist "diagnose_frontend_win11.bat" (
    call diagnose_frontend_win11.bat
) else (
    echo [ERROR] diagnose_frontend_win11.bat 不存在
    echo [INFO] 请先创建诊断脚本
    pause
)
goto MENU

:DIAGNOSE_FRONTEND_GENERAL
echo.
echo [INFO] 前端启动诊断 (通用版)...
if exist "diagnose_frontend_issues.bat" (
    call diagnose_frontend_issues.bat
) else (
    echo [ERROR] diagnose_frontend_issues.bat 不存在
    pause
)
goto MENU

:: ============ 高级功能 ============
:SMART_START
echo.
echo [INFO] 启动智能启动系统...
if exist "smart_start.bat" (
    call smart_start.bat
) else (
    echo [ERROR] smart_start.bat 不存在
    pause
)
goto MENU

:PORT_MANAGER
echo.
echo [INFO] 打开端口管理器...
if exist "port_manager.bat" (
    call port_manager.bat
) else (
    echo [ERROR] port_manager.bat 不存在
    pause
)
goto MENU

:CUSTOM_BACKEND_PORT
echo.
echo [INFO] 自定义端口启动后端服务...
set /p backend_port=请输入后端端口号 (默认8001): 
if "%backend_port%"=="" set backend_port=8001
if exist "start_backend_custom.bat" (
    call start_backend_custom.bat %backend_port%
) else (
    echo [ERROR] start_backend_custom.bat 不存在
    pause
)
goto MENU

:CUSTOM_FRONTEND_PORT
echo.
echo [INFO] 自定义端口启动前端服务...
set /p frontend_port=请输入前端端口号 (默认5173): 
if "%frontend_port%"=="" set frontend_port=5173
if exist "start_frontend_custom.bat" (
    call start_frontend_custom.bat %frontend_port%
) else (
    echo [ERROR] start_frontend_custom.bat 不存在
    pause
)
goto MENU

:: ============ 故障排除 ============
:TROUBLESHOOT_CLEAN_DEPS
echo.
echo [INFO] 清理前端依赖并重新安装...
echo ----------------------------------------------------------------
if not exist "frontend" (
    echo [ERROR] frontend目录不存在
    pause
    goto MENU
)

cd frontend
echo [INFO] 清理npm缓存...
npm cache clean --force

echo [INFO] 删除node_modules...
if exist "node_modules" (
    rmdir /s /q node_modules
    echo [INFO] node_modules已删除
) else (
    echo [INFO] node_modules不存在，跳过删除
)

echo [INFO] 重新安装依赖...
npm install
if errorlevel 1 (
    echo [ERROR] 依赖安装失败
) else (
    echo [SUCCESS] 依赖安装成功
)

cd ..
echo ----------------------------------------------------------------
pause
goto MENU

:TROUBLESHOOT_RELEASE_PORT
echo.
echo [INFO] 强制释放端口5173...
echo ----------------------------------------------------------------
netstat -an | findstr ":5173" >nul 2>&1
if not errorlevel 1 (
    echo [INFO] 发现端口5173被占用，正在释放...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173"') do (
        if "%%a" neq "" (
            echo [INFO] 终止进程 %%a
            taskkill /pid %%a /f >nul 2>&1
        )
    )
    timeout /t 2 >nul
    
    netstat -an | findstr ":5173" >nul 2>&1
    if not errorlevel 1 (
        echo [WARN] 端口仍被占用，可能需要重启计算机
    ) else (
        echo [SUCCESS] 端口5173已释放
    )
) else (
    echo [INFO] 端口5173未被占用
)
echo ----------------------------------------------------------------
pause
goto MENU

:TROUBLESHOOT_CHECK_NODE
echo.
echo [INFO] 检查Node.js环境...
echo ----------------------------------------------------------------
echo [CHECK] Node.js安装状态:
where node >nul 2>&1
if errorlevel 1 (
    echo   [✗] Node.js未找到
    echo   [FIX] 请从 https://nodejs.org/ 下载安装Node.js 18+
) else (
    echo   [✓] Node.js已安装
    echo   版本: 
    node --version
    echo   路径: 
    where node
)

echo [CHECK] npm状态:
where npm >nul 2>&1
if errorlevel 1 (
    echo   [✗] npm未找到
    echo   [FIX] 请重新安装Node.js
) else (
    echo   [✓] npm已安装
    echo   版本: 
    npm --version
    echo   路径: 
    where npm
)

echo [CHECK] 全局npm配置:
echo   npm配置目录: 
npm config get prefix 2>nul || echo   [✗] 无法获取npm配置

echo [CHECK] 环境变量PATH:
echo %PATH% | findstr node >nul
if errorlevel 1 (
    echo   [✗] Node.js路径不在PATH中
) else (
    echo   [✓] Node.js路径在PATH中
)
echo ----------------------------------------------------------------
pause
goto MENU

:TROUBLESHOOT_FULL_REPORT
echo.
echo [INFO] 生成完整诊断报告...
echo ----------------------------------------------------------------
set "REPORT_FILE=system_diagnosis_full.txt"

echo 体育教学辅助系统完整诊断报告 > %REPORT_FILE%
echo 生成时间: %date% %time% >> %REPORT_FILE%
echo. >> %REPORT_FILE%

echo [INFO] 收集系统信息...
echo === 系统信息 === >> %REPORT_FILE%
ver >> %REPORT_FILE%
echo 处理器架构: %PROCESSOR_ARCHITECTURE% >> %REPORT_FILE%
echo. >> %REPORT_FILE%

echo [INFO] 收集Node.js信息...
echo === Node.js环境 === >> %REPORT_FILE%
node --version >> %REPORT_FILE% 2>&1
npm --version >> %REPORT_FILE% 2>&1
where node >> %REPORT_FILE% 2>&1
where npm >> %REPORT_FILE% 2>&1
echo. >> %REPORT_FILE%

echo [INFO] 收集Python信息...
echo === Python环境 === >> %REPORT_FILE%
python --version >> %REPORT_FILE% 2>&1
where python >> %REPORT_FILE% 2>&1
echo. >> %REPORT_FILE%

echo [INFO] 收集端口信息...
echo === 端口占用情况 === >> %REPORT_FILE%
netstat -an | findstr ":5173" >> %REPORT_FILE% 2>&1
netstat -an | findstr ":8001" >> %REPORT_FILE% 2>&1
echo. >> %REPORT_FILE%

echo [INFO] 收集进程信息...
echo === 相关进程 === >> %REPORT_FILE%
tasklist /fi "imagename eq node.exe" >> %REPORT_FILE% 2>&1
tasklist /fi "imagename eq python.exe" >> %REPORT_FILE% 2>&1
echo. >> %REPORT_FILE%

echo [INFO] 收集项目信息...
echo === 项目结构 === >> %REPORT_FILE%
if exist "frontend" (echo frontend目录: 存在 >> %REPORT_FILE%) else (echo frontend目录: 不存在 >> %REPORT_FILE%)
if exist "backend" (echo backend目录: 存在 >> %REPORT_FILE%) else (echo backend目录: 不存在 >> %REPORT_FILE%)
if exist "frontend\package.json" (echo package.json: 存在 >> %REPORT_FILE%) else (echo package.json: 不存在 >> %REPORT_FILE%)
echo. >> %REPORT_FILE%

if exist "frontend" (
    echo [INFO] 收集前端依赖信息...
    echo === 前端依赖 === >> %REPORT_FILE%
    cd frontend
    npm list --depth=0 >> ..\%REPORT_FILE% 2>&1
    cd ..
    echo. >> %REPORT_FILE%
)

echo [SUCCESS] 诊断报告已生成: %REPORT_FILE%
echo [INFO] 请查看报告文件了解详细信息
echo ----------------------------------------------------------------
pause
goto MENU

:EXIT
echo.
echo ================================================================
echo                    感谢使用体育教学辅助系统！                  
echo ================================================================
echo.
echo 如果遇到问题，请：
echo 1. 运行诊断工具 (选项 D1 或 D2)
echo 2. 查看生成的诊断报告
echo 3. 尝试故障排除选项 (T1-T4)
echo.
timeout /t 3 >nul
exit