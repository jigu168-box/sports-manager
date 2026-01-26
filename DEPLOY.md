# 体育教学辅助系统 - 部署指南 (Windows)

本文档详细说明了如何在 Windows Server 环境下部署本系统。

## 1. 环境准备

### 1.1 基础软件
请确保服务器安装了以下软件：
- **Python 3.10+**: [下载链接](https://www.python.org/downloads/) (安装时请勾选 "Add Python to PATH")
- **Node.js 18+**: [下载链接](https://nodejs.org/) (由于本项目使用Vite，建议使用LTS版本)
- **PostgreSQL 14+**: [下载链接](https://www.postgresql.org/download/windows/)
- **Redis (可选)**: 推荐使用 Memurai (Windows下的Redis兼容版) 或 WSL2 Redis，用于缓存和任务队列。

### 1.2 获取代码
将此时所有的项目文件复制到服务器目标目录，例如 `C:\sport-tools`。

## 2. 后端部署 (sports-api)

### 2.1 安装依赖
打开命令提示符 (CMD) 或 PowerShell，进入 api 目录：
```cmd
cd C:\sport-tools\sports-api
pip install -r requirements.txt
```

### 2.2 数据库配置
1. 确保 PostgreSQL 服务已启动。
2. 创建数据库 `sports_db` (或根据 `.env` 配置)。
3. 在 `sports-api` 目录下，复制 `.env.example` 为 `.env` 并根据实际情况修改数据库连接信息：
   ```ini
   DATABASE_URL=postgresql://user:password@localhost/sports_db
   ```

### 2.3 初始化数据
运行以下命令初始化数据库表结构：
```cmd
python -m alembic upgrade head
```
如果这是首次部署，可能需要运行初始化脚本：
```cmd
python init_db_data.py
```

### 2.4 启动服务
使用提供的启动脚本或直接运行：
```cmd
start_backend.bat
```
或者手动运行：
```cmd
python main.py
```
后端服务默认运行在 `http://localhost:8000`。

## 3. 前端部署 (sports-web)

### 3.1 安装依赖
进入 web 目录：
```cmd
cd C:\sport-tools\sports-web
npm install
```

### 3.2 构建生产版本
```cmd
npm run build
```
构建完成后，会生成 `dist` 目录。

### 3.3 静态文件托管
你可以使用 **Nginx for Windows** 或 **IIS** 来托管 `dist` 目录。
如果仅做简单测试，可以使用 `serve`：
```cmd
npm install -g serve
serve -s dist -l 5173
```

## 4. 常见问题
- **端口冲突**: 如果 8000 或 5173 端口被占用，请修改 `.env` 或启动参数。
- **数据库连接失败**: 请检查防火墙设置和 PostgreSQL 用户权限。

## 5. 维护与更新
- 定期备份数据库。
- 更新代码后，记得重新运行 `npm run build` 和 `alembic upgrade head`。
