@echo off
:: 体育教学辅助系统配置文件
:: 可以修改这些默认值来自定义系统行为

:: 默认端口配置
set DEFAULT_BACKEND_PORT=8001
set DEFAULT_FRONTEND_PORT=5173

:: 备用端口配置
set BACKUP_BACKEND_PORT=8002
set BACKUP_FRONTEND_PORT=5174

:: 服务启动超时时间（秒）
set SERVICE_TIMEOUT=30

:: 健康检查间隔（秒）
set HEALTH_CHECK_INTERVAL=5

:: 是否自动打开浏览器
set AUTO_OPEN_BROWSER=true

:: 日志级别 (DEBUG, INFO, WARN, ERROR)
set LOG_LEVEL=INFO

:: 是否启用详细输出
set VERBOSE_OUTPUT=true

:: 数据库文件路径
set DATABASE_PATH=sports_teaching.db

:: 备份目录
set BACKUP_DIR=backups

echo [CONFIG] 配置文件已加载
echo [CONFIG] 后端默认端口: %DEFAULT_BACKEND_PORT%
echo [CONFIG] 前端默认端口: %DEFAULT_FRONTEND_PORT%