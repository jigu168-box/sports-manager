@echo off
chcp 65001 >nul
echo ========================================
echo 体育教学系统 - 统一8000端口启动
echo ========================================
echo.

echo [1/2] 启动后端服务 (端口8000)...
echo 后端将在新窗口中启动
start "后端服务 - http://localhost:8000" cmd /k "cd sports-api && python main.py"
timeout /t 5 >nul

echo.
echo [2/2] 启动前端服务 (端口5173)...
echo 前端将在新窗口中启动
start "前端服务 - http://localhost:5173" cmd /k "cd sports-web && npm run dev"

echo.
echo ========================================
echo 启动完成！
echo ========================================
echo 服务地址:
echo   后端API: http://localhost:8000
echo   前端界面: http://localhost:5173
echo   API文档: http://localhost:8000/docs
echo.
echo 注意: 前端通过Vite代理访问后端API
echo       前端请求 /api/* 会自动转发到 http://localhost:8000/api/*
echo ========================================
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:5173

