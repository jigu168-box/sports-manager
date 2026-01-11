@echo off
chcp 65001 >nul
title 体育教学辅助系统 - 端口管理器
color 0C

:MENU
cls
echo.
echo ================================================================
echo                        端口管理器                            
echo ================================================================
echo.
echo   [1] 查看所有端口占用情况                                     
echo   [2] 查看指定端口占用情况                                     
echo   [3] 释放指定端口                                             
echo   [4] 查看常用端口状态 (5173, 8001, 8080, 5000)               
echo   [5] 批量释放常用端口                                         
echo   [0] 返回主菜单                                               
echo.
echo ================================================================
echo.
set /p choice=请选择操作 (0-5): 

if "%choice%"=="1" goto SHOW_ALL_PORTS
if "%choice%"=="2" goto SHOW_SPECIFIC_PORT
if "%choice%"=="3" goto KILL_PORT
if "%choice%"=="4" goto SHOW_COMMON_PORTS
if "%choice%"=="5" goto KILL_COMMON_PORTS
if "%choice%"=="0" goto EXIT

echo 无效选择，请重新输入...
timeout /t 2 >nul
goto MENU

:SHOW_ALL_PORTS
echo.
echo [INFO] 显示所有端口占用情况...
echo ================================================================
netstat -ano | findstr LISTENING
echo ================================================================
pause
goto MENU

:SHOW_SPECIFIC_PORT
echo.
set /p port=请输入要查看的端口号: 
if "%port%"=="" (
    echo [ERROR] 端口号不能为空
    pause
    goto MENU
)

echo [INFO] 查看端口 %port% 的占用情况...
echo ================================================================
netstat -ano | findstr :%port%
if errorlevel 1 (
    echo [INFO] 端口 %port% 未被占用
) else (
    echo.
    echo [INFO] 端口 %port% 的进程详情:
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%port%') do (
        echo 进程ID: %%a
        tasklist /fi "pid eq %%a" /fo table /nh 2>nul
    )
)
echo ================================================================
pause
goto MENU

:KILL_PORT
echo.
set /p port=请输入要释放的端口号: 
if "%port%"=="" (
    echo [ERROR] 端口号不能为空
    pause
    goto MENU
)

echo [INFO] 正在释放端口 %port%...
netstat -ano | findstr :%port% >nul
if errorlevel 1 (
    echo [INFO] 端口 %port% 未被占用
) else (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%port%') do (
        echo [INFO] 终止进程 %%a (占用端口 %port%)
        tasklist /fi "pid eq %%a" /fo table /nh 2>nul
        taskkill /pid %%a /f >nul 2>&1
        if not errorlevel 1 (
            echo [SUCCESS] 进程 %%a 已终止
        ) else (
            echo [ERROR] 无法终止进程 %%a
        )
    )
    
    timeout /t 2 >nul
    
    :: 验证端口是否已释放
    netstat -ano | findstr :%port% >nul
    if errorlevel 1 (
        echo [SUCCESS] 端口 %port% 已成功释放
    ) else (
        echo [WARN] 端口 %port% 可能仍被占用
    )
)
pause
goto MENU

:SHOW_COMMON_PORTS
echo.
echo [INFO] 检查常用端口状态...
echo ================================================================
echo 端口 5173 (Vite默认):
netstat -ano | findstr :5173
if errorlevel 1 echo   未被占用

echo.
echo 端口 8001 (FastAPI默认):
netstat -ano | findstr :8001
if errorlevel 1 echo   未被占用

echo.
echo 端口 8080 (备用Web):
netstat -ano | findstr :8080
if errorlevel 1 echo   未被占用

echo.
echo 端口 5000 (Flask默认):
netstat -ano | findstr :5000
if errorlevel 1 echo   未被占用

echo ================================================================
pause
goto MENU

:KILL_COMMON_PORTS
echo.
echo [WARN] 即将释放常用端口: 5173, 8001, 8080, 5000
set /p confirm=确认执行吗? (Y/N): 
if /i not "%confirm%"=="Y" goto MENU

echo [INFO] 正在释放常用端口...

:: 释放端口 5173
echo [INFO] 释放端口 5173...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    taskkill /pid %%a /f >nul 2>&1
)

:: 释放端口 8001
echo [INFO] 释放端口 8001...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8001') do (
    taskkill /pid %%a /f >nul 2>&1
)

:: 释放端口 8080
echo [INFO] 释放端口 8080...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080') do (
    taskkill /pid %%a /f >nul 2>&1
)

:: 释放端口 5000
echo [INFO] 释放端口 5000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do (
    taskkill /pid %%a /f >nul 2>&1
)

echo [INFO] 等待进程完全停止...
timeout /t 3 >nul

echo [SUCCESS] 常用端口释放完成
pause
goto MENU

:EXIT
exit /b 0