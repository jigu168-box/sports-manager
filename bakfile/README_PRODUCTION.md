# 🏫 体育教学辅助系统 - 生产部署指南

## 📋 系统概述

体育教学辅助系统是一个现代化的学校体育管理平台，提供学生管理、班级管理、体测数据管理和统计分析等功能。

### ✨ 主要功能
- 👥 **用户管理**：支持管理员、教师、学生多角色权限控制
- 🎓 **学生管理**：完整的学生信息管理和档案维护
- 🏫 **班级管理**：班级创建、编辑和学生分配
- 🏃 **体测管理**：体测数据录入、审核和成绩管理
- 📊 **统计分析**：多维度数据统计和可视化报表
- 📱 **响应式设计**：支持PC、平板、手机多端访问

### 🏗️ 技术架构
- **前端**：React 18 + Vite + Ant Design + Redux Toolkit
- **后端**：FastAPI + SQLAlchemy + PostgreSQL
- **部署**：Docker + Nginx + 自动化脚本
- **监控**：Prometheus + Grafana

---

## 🚀 快速部署（推荐新手）

### 📋 系统要求
- Windows 10/11 或 macOS 或 Linux
- 至少 4GB 内存
- 至少 10GB 可用磁盘空间
- 稳定的网络连接

### 🔧 环境准备

#### 1. 安装Docker Desktop
- **Windows/macOS**：访问 [Docker官网](https://www.docker.com/products/docker-desktop) 下载安装
- **Linux**：参考 [Docker安装文档](https://docs.docker.com/engine/install/)

#### 2. 验证安装
打开命令行/终端，运行：
```bash
docker --version
docker compose version
```

### 🎯 一键部署

#### Windows用户
1. 双击运行 `start_production.bat`
2. 等待自动部署完成
3. 浏览器访问 http://localhost

#### macOS/Linux用户
```bash
# 赋予执行权限
chmod +x deploy.sh

# 运行部署脚本
./deploy.sh
```

### 🔑 默认账号
- **管理员账号**：admin / admin123
- **教师账号**：teacher / teacher123

---

## 🛠️ 手动部署（高级用户）

### 1. 克隆项目
```bash
git clone <项目地址>
cd sports-teaching-system
```

### 2. 环境配置
复制环境变量文件：
```bash
cp .env.example .env.production
```

编辑 `.env.production` 文件：
```env
# 数据库配置
DATABASE_URL=postgresql://sports_user:your_secure_password@postgres:5432/sports_db
POSTGRES_PASSWORD=your_secure_password

# JWT密钥（请修改为随机字符串）
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production

# 环境设置
ENVIRONMENT=production
DEBUG=false

# 域名配置（如果有域名）
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 3. 构建和启动
```bash
# 构建镜像
docker compose -f docker-compose.production.yml build

# 启动服务
docker compose -f docker-compose.production.yml up -d

# 查看状态
docker compose -f docker-compose.production.yml ps
```

### 4. 初始化数据
```bash
# 创建管理员用户（如果需要）
docker compose -f docker-compose.production.yml exec backend python init_db.py
```

---

## 📊 服务访问

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端应用 | http://localhost | 主要应用界面 |
| 后端API | http://localhost/api | API接口 |
| API文档 | http://localhost/api/docs | Swagger文档 |
| 监控面板 | http://localhost:3001 | Grafana监控 |
| 数据库 | localhost:5432 | PostgreSQL |

---

## 🔧 运维管理

### 📋 常用命令

```bash
# 查看服务状态
docker compose -f docker-compose.production.yml ps

# 查看日志
docker compose -f docker-compose.production.yml logs -f

# 重启服务
docker compose -f docker-compose.production.yml restart

# 停止服务
docker compose -f docker-compose.production.yml down

# 更新服务
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d
```

### 💾 数据备份

```bash
# 备份数据库
docker compose -f docker-compose.production.yml exec postgres pg_dump -U sports_user sports_db > backup_$(date +%Y%m%d_%H%M%S).sql

# 恢复数据库
docker compose -f docker-compose.production.yml exec -T postgres psql -U sports_user sports_db < backup_file.sql
```

### 📊 监控和日志

- **应用日志**：`docker compose logs -f backend frontend`
- **数据库日志**：`docker compose logs -f postgres`
- **Nginx日志**：`docker compose logs -f nginx`
- **系统监控**：访问 http://localhost:3001 查看Grafana面板

---

## 🔒 安全配置

### 🔑 密码安全
1. **修改默认密码**：首次登录后立即修改admin密码
2. **数据库密码**：修改 `.env.production` 中的数据库密码
3. **JWT密钥**：设置强随机的SECRET_KEY

### 🌐 网络安全
1. **防火墙**：只开放必要端口（80, 443）
2. **HTTPS**：生产环境建议配置SSL证书
3. **域名绑定**：配置CORS_ORIGINS限制访问域名

### 🛡️ 数据安全
1. **定期备份**：设置自动备份计划
2. **访问控制**：合理分配用户权限
3. **审计日志**：启用操作日志记录

---

## 🆘 故障排除

### 常见问题

#### 1. 端口占用
```bash
# 检查端口占用
netstat -tulpn | grep :80

# 停止占用进程或修改端口配置
```

#### 2. 内存不足
```bash
# 检查内存使用
docker stats

# 清理无用镜像
docker system prune -a
```

#### 3. 数据库连接失败
```bash
# 检查数据库状态
docker compose -f docker-compose.production.yml logs postgres

# 重启数据库
docker compose -f docker-compose.production.yml restart postgres
```

#### 4. 前端无法访问
```bash
# 检查Nginx状态
docker compose -f docker-compose.production.yml logs nginx

# 检查前端构建
docker compose -f docker-compose.production.yml logs frontend
```

### 📞 技术支持

如遇到问题，请按以下步骤：

1. **查看日志**：`docker compose logs -f`
2. **检查状态**：`docker compose ps`
3. **重启服务**：`docker compose restart`
4. **联系支持**：提供错误日志和系统信息

---

## 📈 性能优化

### 🚀 生产优化建议

1. **资源配置**
   - 推荐配置：4核CPU + 8GB内存
   - 数据库：SSD存储，定期优化索引

2. **缓存策略**
   - 启用Redis缓存
   - 配置CDN加速静态资源

3. **监控告警**
   - 设置资源使用告警
   - 配置服务可用性监控

4. **扩展部署**
   - 支持多实例负载均衡
   - 数据库读写分离

---

## 📝 更新日志

### v1.0.0 (2026-01-08)
- ✅ 完整的生产环境部署
- ✅ 用户认证和权限管理
- ✅ 学生和班级管理
- ✅ 体测数据管理和统计
- ✅ Docker容器化部署
- ✅ 监控和日志系统

---

## 📄 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目！

---

**🎉 恭喜！您已成功部署体育教学辅助系统！**

如有任何问题，请查看故障排除部分或联系技术支持。