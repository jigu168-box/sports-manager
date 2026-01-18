@echo off
chcp 65001 >nul
echo ========================================
echo 修复并重启服务
echo ========================================
echo.

echo [1/5] 检查配置...
echo 检查 Vite 配置文件...
findstr "localhost:8000" sports-web\vite.config.js >nul
if errorlevel 1 (
    echo ✗ Vite配置可能有问题
    echo 请确保 vite.config.js 中的代理指向 localhost:8000
) else (
    echo ✓ Vite配置正确
)

echo.
echo [2/5] 停止现有服务...
echo 正在查找并停止端口占用...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    echo 停止端口8000的进程 %%a
    taskkill /PID %%a /F >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    echo 停止端口5173的进程 %%a
    taskkill /PID %%a /F >nul 2>&1
)
timeout /t 2 >nul

echo.
echo [3/5] 验证数据库...
python diagnose_api_issue.py

echo.
echo [4/5] 启动后端服务...
start "后端服务 - http://localhost:8000" cmd /k "cd sports-api && python main.py"
echo 等待后端启动...
timeout /t 5 >nul

echo.
echo [5/5] 启动前端服务...
start "前端服务 - http://localhost:5173" cmd /k "cd sports-web && npm run dev"
echo 等待前端启动...
timeout /t 5 >nul

echo.
echo ========================================
echo 修复完成！
echo ========================================
echo.
echo 服务地址:
echo   后端: http://localhost:8000
echo   前端: http://localhost:5173
echo   API测试: http://localhost:8000/api/national-standards/items
echo.
echo 重要提示:
echo   1. 前端运行在 5173 端口（不是3000）
echo   2. 如果还是失败，请按 Ctrl+F5 强制刷新浏览器
echo   3. 查看浏览器控制台（F12）的错误信息
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:5173
