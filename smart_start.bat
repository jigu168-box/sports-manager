@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 智能启动
color 0F

:: 加载配置
call config.bat >nul

echo.
echo ================================================================
echo                        智能启动系统                          
echo ================================================================
echo.

:: 智能检测可用端口
echo [INFO] 智能检测可用端口...

:: 检测后端端口
set BACKEND_PORT=%DEFAULT_BACKEND_PORT%
netstat -an | findstr :%DEFAULT_BACKEND_PORT% >nul
if not errorlevel 1 (
    echo [WARN] 默认后端端口 %DEFAULT_BACKEND_PORT% 已被占用
    set BACKEND_PORT=%BACKUP_BACKEND_PORT%
    netstat -an | findstr :%BACKUP_BACKEND_PORT% >nul
    if not errorlevel 1 (
        echo [WARN] 备用后端端口 %BACKUP_BACKEND_PORT% 也被占用
        :: 自动寻找可用端口
        for /l %%i in (8003,1,8010) do (
            netstat -an | findstr :%%i >nul
            if errorlevel 1 (
                set BACKEND_PORT=%%i
                goto BACKEND_PORT_FOUND
            )
        )
        echo [ERROR] 无法找到可用的后端端口
        pause
        exit /b 1
    )
)
:BACKEND_PORT_FOUND
echo [INFO] 后端将使用端口: %BACKEND_PORT%

:: 检测前端端口
set FRONTEND_PORT=%DEFAULT_FRONTEND_PORT%
netstat -an | findstr :%DEFAULT_FRONTEND_PORT% >nul
if not errorlevel 1 (
    echo [WARN] 默认前端端口 %DEFAULT_FRONTEND_PORT% 已被占用
    set FRONTEND_PORT=%BACKUP_FRONTEND_PORT%
    netstat -an | findstr :%BACKUP_FRONTEND_PORT% >nul
    if not errorlevel 1 (
        echo [WARN] 备用前端端口 %BACKUP_FRONTEND_PORT% 也被占用
        :: 自动寻找可用端口
        for /l %%i in (5175,1,5185) do (
            netstat -an | findstr :%%i >nul
            if errorlevel 1 (
                set FRONTEND_PORT=%%i
                goto FRONTEND_PORT_FOUND
            )
        )
        echo [ERROR] 无法找到可用的前端端口
        pause
        exit /b 1
    )
)
:FRONTEND_PORT_FOUND
echo [INFO] 前端将使用端口: %FRONTEND_PORT%

echo.
echo [INFO] 端口分配完成
echo [INFO] 后端端口: %BACKEND_PORT%
echo [INFO] 前端端口: %FRONTEND_PORT%
echo.

:: 询问用户启动选项
echo 请选择启动方式:
echo [1] 只启动后端 (端口: %BACKEND_PORT%)
echo [2] 只启动前端 (端口: %FRONTEND_PORT%)
echo [3] 同时启动前后端
echo [0] 取消
echo.
set /p start_choice=请选择 (0-3): 

if "%start_choice%"=="1" goto SMART_START_BACKEND
if "%start_choice%"=="2" goto SMART_START_FRONTEND
if "%start_choice%"=="3" goto SMART_START_ALL
if "%start_choice%"=="0" goto EXIT

echo 无效选择
pause
exit /b 1

:SMART_START_BACKEND
echo.
echo [INFO] 智能启动后端服务 (端口: %BACKEND_PORT%)...
start "后端服务 - 端口 %BACKEND_PORT%" cmd /c "start_backend_custom.bat %BACKEND_PORT%"
echo [SUCCESS] 后端服务启动命令已执行
goto SHOW_RESULTS

:SMART_START_FRONTEND
echo.
echo [INFO] 智能启动前端服务 (端口: %FRONTEND_PORT%)...
start "前端服务 - 端口 %FRONTEND_PORT%" cmd /c "start_frontend_custom.bat %FRONTEND_PORT%"
echo [SUCCESS] 前端服务启动命令已执行
goto SHOW_RESULTS

:SMART_START_ALL
echo.
echo [INFO] 智能启动全部服务...
echo [INFO] 启动后端服务 (端口: %BACKEND_PORT%)...
start "后端服务 - 端口 %BACKEND_PORT%" cmd /c "start_backend_custom.bat %BACKEND_PORT%"

echo [INFO] 等待后端启动...
timeout /t 5 >nul

echo [INFO] 启动前端服务 (端口: %FRONTEND_PORT%)...
start "前端服务 - 端口 %FRONTEND_PORT%" cmd /c "start_frontend_custom.bat %FRONTEND_PORT%"

echo [SUCCESS] 全部服务启动命令已执行
goto SHOW_RESULTS

:SHOW_RESULTS
echo.
echo ================================================================
echo                        启动完成                              
echo ================================================================
if "%start_choice%"=="1" (
    echo   后端服务: http://localhost:%BACKEND_PORT%
    echo   API文档:  http://localhost:%BACKEND_PORT%/docs
) else if "%start_choice%"=="2" (
    echo   前端服务: http://localhost:%FRONTEND_PORT%
) else if "%start_choice%"=="3" (
    echo   后端服务: http://localhost:%BACKEND_PORT%
    echo   API文档:  http://localhost:%BACKEND_PORT%/docs
    echo   前端服务: http://localhost:%FRONTEND_PORT%
)
echo.
echo   服务窗口已在后台打开
echo   如需停止服务，请关闭对应的服务窗口或使用停止脚本
echo ================================================================

:: 自动打开浏览器（如果配置启用）
if "%AUTO_OPEN_BROWSER%"=="true" (
    if "%start_choice%"=="2" (
        echo [INFO] 自动打开前端页面...
        start http://localhost:%FRONTEND_PORT%
    ) else if "%start_choice%"=="3" (
        echo [INFO] 自动打开前端页面...
        start http://localhost:%FRONTEND_PORT%
        timeout /t 2 >nul
        echo [INFO] 自动打开API文档...
        start http://localhost:%BACKEND_PORT%/docs
    )
)

pause

:EXIT
exit /b 0