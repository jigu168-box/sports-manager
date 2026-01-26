# Docker 部署指南 (推荐)

本指南介绍如何使用 Docker Compose 一键部署"体育教学辅助系统"。这是最简单、兼容性最好的部署方式。

## 1. 前置要求

请确保你的服务器安装了以下软件：
- **Docker**: [Docker Desktop (Windows/Mac)](https://www.docker.com/products/docker-desktop/) 或 [Docker Engine (Linux)](https://docs.docker.com/engine/install/)
- **Docker Compose**: (现代 Docker 版本已内置)

## 2. 快速启动

1. **下载代码**: 将项目文件复制到服务器。

2. **启动服务**:
   在项目根目录（含有 `docker-compose.yml` 的目录）运行：
   ```bash
   docker-compose up -d
   ```
   如果是较新名版本的 Docker，命令可能是：
   ```bash
   docker compose up -d
   ```

3. **等待初始化**:
   首次启动需要下载镜像、构建前端和初始化数据库，可能需要几分钟。
   你可以使用以下命令查看日志：
   ```bash
   docker-compose logs -f
   ```

## 3. 访问系统

服务启动成功后，即可访问：
- **Web 界面**: `http://localhost` (或服务器IP)
- **API 文档**: `http://localhost/api/docs`

## 4. 常用维护命令

- **停止服务**:
  ```bash
  docker-compose down
  ```

- **更新代码并重启**:
  ```bash
  # 拉取最新代码后
  docker-compose up -d --build
  ```

- **查看数据库状态**:
  ```bash
  docker-compose exec db psql -U sports_user -d sports_db -c "\dt"
  ```

## 5. 配置说明

默认配置使用 `docker-compose.yml` 中的环境变量。如果需要自定义（如修改数据库密码），可以创建一个 `.env` 文件（参考 `.env.example`）放在同级目录下，Docker 会自动读取。
