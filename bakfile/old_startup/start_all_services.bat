@echo off
chcp 65001 >nul
echo ========================================
echo 体育教学系统 - 一键启动
echo ========================================
echo.

echo [1/4] 检查数据库...
python diagnose_api_issue.py
if errorlevel 1 (
    echo 诊断失败，请检查错误信息
    pause
    exit /b 1
)

echo.
echo [2/4] 启动后端服务...
echo 后端将在新窗口中启动
start "后端服务 - http://localhost:8000" cmd /k "cd sports-api && python main.py"
timeout /t 3 >nul

echo.
echo [3/4] 启动前端服务...
echo 前端将在新窗口中启动
start "前端服务 - http://localhost:3000" cmd /k "cd sports-web && npm start"

echo.
echo [4/4] 启动完成！
echo ========================================
echo 服务地址:
echo   后端: http://localhost:8000
echo   前端: http://localhost:3000
echo   API文档: http://localhost:8000/docs
echo.
echo 测试页面:
echo   测试项目配置: http://localhost:3000 (导航到测试项目)
echo   API测试: 打开 debug_api_test.html
echo ========================================
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:3000
