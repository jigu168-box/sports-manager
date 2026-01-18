# 体育教学辅助系统 - 生产环境部署指南

## 🚀 快速部署

### 1. 环境准备

**系统要求:**
- Linux/macOS/Windows (推荐 Ubuntu 20.04+)
- Docker 20.10+
- Docker Compose 2.0+
- 至少 4GB RAM
- 至少 20GB 磁盘空间

**安装 Docker:**
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量 (必须修改)
nano .env
```

**必须修改的关键配置:**
```bash
# 生成安全密钥
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

# 数据库密码
POSTGRES_PASSWORD=your-secure-database-password

# Redis密码
REDIS_PASSWORD=your-secure-redis-password

# 域名配置
DOMAIN=yourdomain.com
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 3. 一键部署

```bash
# 给部署脚本执行权限
chmod +x deploy.sh

# 执行部署
./deploy.sh
```

## 📋 手动部署步骤

### 1. 创建必要目录
```bash
mkdir -p backups nginx/logs sports-api/logs sports-api/uploads
mkdir -p monitoring/grafana/{dashboards,datasources}
```

### 2. 生成SSL证书
```bash
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout nginx/ssl/key.pem \
    -out nginx/ssl/cert.pem \
    -subj "/C=CN/ST=State/L=City/O=Organization/CN=yourdomain.com"
```

### 3. 启动服务
```bash
# 构建镜像
docker-compose -f docker-compose.production.yml build

# 启动基础服务
docker-compose -f docker-compose.production.yml up -d postgres redis

# 等待数据库启动
sleep 30

# 启动应用服务
docker-compose -f docker-compose.production.yml up -d backend frontend nginx

# 初始化数据库
docker-compose -f docker-compose.production.yml exec backend python init_db.py
```

### 4. 启动监控 (可选)
```bash
docker-compose -f docker-compose.production.yml --profile monitoring up -d
```

## 🔧 服务管理

### 常用命令
```bash
# 查看服务状态
docker-compose -f docker-compose.production.yml ps

# 查看日志
docker-compose -f docker-compose.production.yml logs -f

# 重启服务
docker-compose -f docker-compose.production.yml restart

# 停止服务
docker-compose -f docker-compose.production.yml down

# 更新服务
docker-compose -f docker-compose.production.yml pull
docker-compose -f docker-compose.production.yml up -d
```

### 数据库管理
```bash
# 备份数据库
./deploy.sh backup

# 连接数据库
docker-compose -f docker-compose.production.yml exec postgres psql -U sports_user -d sports_db

# 查看数据库状态
docker-compose -f docker-compose.production.yml exec postgres pg_isready
```

## 🔒 安全配置

### 1. 防火墙设置
```bash
# Ubuntu UFW
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 2. SSL证书配置 (Let's Encrypt)
```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# 自动续期
sudo crontab -e
# 添加: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 3. 修改默认密码
```bash
# 登录系统后立即修改
# 管理员: admin/admin123 -> 新密码
# 教师: teacher/teacher123 -> 新密码
```

## 📊 监控和维护

### 访问地址
- **应用首页**: http://yourdomain.com
- **API文档**: http://yourdomain.com/docs (仅开发环境)
- **健康检查**: http://yourdomain.com/health
- **Grafana**: http://yourdomain.com:3001
- **Prometheus**: http://yourdomain.com:9090

### 监控指标
- 应用响应时间
- 数据库连接数
- 内存和CPU使用率
- 磁盘空间使用
- 错误率统计

### 日志管理
```bash
# 应用日志
docker-compose -f docker-compose.production.yml logs backend

# Nginx日志
docker-compose -f docker-compose.production.yml exec nginx tail -f /var/log/nginx/access.log

# 数据库日志
docker-compose -f docker-compose.production.yml logs postgres
```

## 🔄 备份和恢复

### 自动备份
系统每天凌晨2点自动备份数据库到 `./backups` 目录

### 手动备份
```bash
# 数据库备份
./deploy.sh backup

# 文件备份
tar -czf backup_$(date +%Y%m%d).tar.gz sports-api/uploads
```

### 数据恢复
```bash
# 恢复数据库
docker-compose -f docker-compose.production.yml exec -T postgres pg_restore -U sports_user -d sports_db < backup_file.sql

# 恢复文件
tar -xzf backup_files.tar.gz
```

## 🚨 故障排除

### 常见问题

1. **服务启动失败**
   ```bash
   # 检查日志
   docker-compose -f docker-compose.production.yml logs
   
   # 检查端口占用
   netstat -tlnp | grep :80
   ```

2. **数据库连接失败**
   ```bash
   # 检查数据库状态
   docker-compose -f docker-compose.production.yml exec postgres pg_isready
   
   # 重启数据库
   docker-compose -f docker-compose.production.yml restart postgres
   ```

3. **内存不足**
   ```bash
   # 检查内存使用
   docker stats
   
   # 清理未使用的镜像
   docker system prune -a
   ```

### 性能优化

1. **数据库优化**
   - 定期执行 VACUUM 和 ANALYZE
   - 监控慢查询
   - 调整连接池大小

2. **缓存优化**
   - 配置 Redis 内存策略
   - 启用 Nginx 缓存
   - 使用 CDN 加速静态资源

3. **应用优化**
   - 调整 worker 进程数
   - 启用 Gzip 压缩
   - 优化数据库查询

## 📞 技术支持

如遇到问题，请按以下步骤排查：

1. 查看应用日志
2. 检查系统资源使用情况
3. 验证网络连接
4. 检查配置文件

**日志收集命令:**
```bash
# 收集所有日志
mkdir -p debug_logs
docker-compose -f docker-compose.production.yml logs > debug_logs/all_services.log
docker stats --no-stream > debug_logs/resource_usage.log
df -h > debug_logs/disk_usage.log
free -h > debug_logs/memory_usage.log
```

---

**注意**: 这是一个生产级别的部署方案，包含了安全、监控、备份等完整功能。请根据实际需求调整配置。