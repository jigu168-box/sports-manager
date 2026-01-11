# 生产环境部署检查清单

## 🔒 安全配置（必须修改）

### 1. 环境变量配置
创建 `.env.production` 文件：
```bash
# 应用配置
DEBUG=false
SECRET_KEY=your-super-secure-random-key-here-32-chars-min
APP_ENV=production

# 数据库配置（推荐PostgreSQL）
DATABASE_URL=postgresql://user:password@localhost:5432/sports_db

# Redis配置
REDIS_URL=redis://localhost:6379/0

# 安全配置
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 2. 数据库升级
- 从SQLite迁移到PostgreSQL/MySQL
- 配置数据库连接池
- 设置定期备份策略

### 3. 默认账户处理
- 立即修改默认密码
- 删除或禁用测试账户
- 实施强密码策略

## 🏗️ 基础设施配置

### 1. 反向代理（Nginx）
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://frontend:80;
    }
    
    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 2. 监控和日志
- 配置日志聚合（ELK Stack或类似）
- 设置应用监控（Prometheus + Grafana）
- 配置错误追踪（Sentry）

### 3. 备份策略
- 数据库定期备份
- 文件存储备份
- 配置文件版本控制

## 📊 性能优化

### 1. 缓存策略
- Redis缓存热点数据
- 静态文件CDN
- 数据库查询优化

### 2. 负载均衡
- 多实例部署
- 健康检查配置
- 自动扩缩容

## 🔍 监控指标

### 关键监控项
- 应用响应时间
- 数据库连接数
- 内存和CPU使用率
- 错误率和异常
- 用户活跃度

## 🚀 部署流程

### 1. CI/CD管道
- 自动化测试
- 代码质量检查
- 自动部署
- 回滚机制

### 2. 环境隔离
- 开发环境
- 测试环境  
- 预生产环境
- 生产环境

## ✅ 上线前检查

- [ ] 所有默认密码已修改
- [ ] 生产环境配置已应用
- [ ] HTTPS证书已配置
- [ ] 数据库已迁移到生产级别
- [ ] 监控和日志已配置
- [ ] 备份策略已实施
- [ ] 性能测试已通过
- [ ] 安全扫描已完成