@echo off
echo ========================================
echo 体育教学辅助系统 - 快速启动脚本
echo ========================================
echo.

echo 正在启动后端服务器...
cd backend
start "后端服务器" cmd /k "py simple_fastapi.py"
cd ..

echo 等待后端服务器启动...
timeout /t 3 /nobreak >nul

echo 正在启动前端服务器...
cd frontend
start "前端服务器" cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo 系统启动完成！
echo ========================================
echo 前端地址: http://localhost:5173 或 http://localhost:5174
echo 后端API: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
echo 默认账户:
echo 管理员: admin / admin123
echo 教师: teacher / teacher123
echo.
echo 按任意键退出...
pause >nul