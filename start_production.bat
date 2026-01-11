@echo off
chcp 65001 >nul
echo.
echo ========================================
echo 🚀 体育教学辅助系统 - 生产环境启动
echo ========================================
echo.

:: 检查Docker是否安装
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误：未检测到Docker，请先安装Docker Desktop
    echo 📥 下载地址：https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

:: 检查docker-compose是否可用
docker compose version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误：Docker Compose不可用，请确保Docker Desktop正在运行
    pause
    exit /b 1
)

echo ✅ Docker环境检查通过
echo.

:: 停止现有容器
echo 🛑 停止现有容器...
docker compose -f docker-compose.production.yml down

:: 构建并启动生产环境
echo 🔨 构建生产环境镜像...
docker compose -f docker-compose.production.yml build

echo 🚀 启动生产环境...
docker compose -f docker-compose.production.yml up -d

:: 等待服务启动
echo ⏳ 等待服务启动...
timeout /t 10 /nobreak >nul

:: 检查服务状态
echo 📊 检查服务状态...
docker compose -f docker-compose.production.yml ps

echo.
echo ========================================
echo 🎉 生产环境启动完成！
echo ========================================
echo.
echo 📱 前端访问地址：http://localhost
echo 🔧 后端API地址：http://localhost/api
echo 📊 监控面板：http://localhost:3001
echo.
echo 💡 默认管理员账号：
echo    用户名：admin
echo    密码：admin123
echo.
echo 📋 常用命令：
echo    查看日志：docker compose -f docker-compose.production.yml logs -f
echo    停止服务：docker compose -f docker-compose.production.yml down
echo    重启服务：docker compose -f docker-compose.production.yml restart
echo.
echo 按任意键退出...
pause >nul