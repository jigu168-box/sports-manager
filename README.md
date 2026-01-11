# 🏫 体育教学辅助系统 - 生产就绪版本

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)

> 🎉 **完全生产就绪的体育教学管理系统** - 从开发原型到企业级应用的完整转换

## 📋 项目概述

体育教学辅助系统是一个现代化的学校体育管理平台，经过全面的生产化改进，现已具备企业级应用的所有特性。系统提供完整的学生管理、班级管理、体测数据管理和统计分析功能，支持Docker一键部署。

### ✨ 核心特性

- 🔐 **安全认证**：JWT令牌 + bcrypt密码加密 + 细粒度权限控制
- 👥 **多角色权限**：管理员、教师、学生权限控制，支持资源级权限
- 🎓 **学生管理**：完整的学生档案和学籍管理，支持照片上传
- 🏫 **班级管理**：班级创建、教师分配、学生关联
- 🏃 **体测管理**：体测数据录入、审核、成绩计算
- 📊 **统计分析**：多维度数据统计和可视化图表
- 📱 **响应式设计**：支持PC、平板、手机多端访问
- 🐳 **Docker部署**：一键部署，运维友好
- 📁 **文件管理**：支持图片、文档上传，自动缩略图生成
- 📋 **数据导出**：Excel、CSV、PDF格式导出，支持模板下载
- 🛡️ **安全防护**：API限流、SQL注入防护、XSS防护、安全头部
- ⚡ **性能优化**：Redis缓存、数据库连接池、异步处理

## 🚀 快速开始

### 📋 系统要求

- **操作系统**：Windows 10/11、macOS、Linux
- **内存**：至少 4GB RAM
- **存储**：至少 10GB 可用空间
- **软件**：Docker Desktop

### ⚡ 一键部署

#### Windows 用户
```bash
# 1. 下载项目
git clone https://github.com/jigu1688/sporttools-kiro.git
cd sporttools-kiro

# 2. 一键部署
双击运行 start_production.bat

# 3. 访问系统
浏览器打开 http://localhost
```

#### macOS/Linux 用户
```bash
# 1. 下载项目
git clone https://github.com/jigu1688/sporttools-kiro.git
cd sporttools-kiro

# 2. 运行部署脚本
chmod +x deploy.sh
./deploy.sh

# 3. 访问系统
浏览器打开 http://localhost
```

### 🔑 默认账号

| 角色 | 用户名 | 密码 | 权限 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 全部功能 |
| 教师 | teacher | teacher123 | 教学管理 |

> ⚠️ **安全提醒**：生产环境请立即修改默认密码！

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端 (React)   │────│  Nginx (反向代理) │────│  后端 (FastAPI)  │
│   Ant Design    │    │   SSL/HTTPS     │    │   JWT认证       │
│   Redux Toolkit │    │   负载均衡       │    │   权限控制       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                       ┌─────────────────┐    ┌─────────────────┐
                       │  Redis (缓存)    │    │ PostgreSQL (DB) │
                       │  会话存储        │    │  数据持久化      │
                       └─────────────────┘    └─────────────────┘
                                                        │
                       ┌─────────────────┐    ┌─────────────────┐
                       │ Grafana (监控)   │    │ Prometheus (指标)│
                       │  可视化面板      │    │  性能监控        │
                       └─────────────────┘    └─────────────────┘
```

## 🎯 功能模块

### 👥 用户管理
- ✅ 用户注册和登录
- ✅ 多角色权限控制（管理员/教师/学生）
- ✅ 用户信息管理和权限分配
- ✅ 安全的密码加密存储
- ✅ JWT令牌认证和会话管理

### 🎓 学生管理
- ✅ 学生档案创建和编辑
- ✅ 学生信息批量导入导出
- ✅ 学籍号管理和验证
- ✅ 学生照片上传（计划中）
- ✅ 家庭信息管理

### 🏫 班级管理
- ✅ 班级创建和编辑
- ✅ 教师分配和管理
- ✅ 学生班级关联
- ✅ 班级统计信息
- ✅ 学年管理

### 🏃 体测管理
- ✅ 体测项目配置
- ✅ 体测数据录入和编辑
- ✅ 成绩计算和等级评定
- ✅ 体测数据审核流程
- ✅ 体测记录历史查询

### 📊 统计分析
- ✅ 多维度数据统计
- ✅ 可视化图表展示
- ✅ 年级对比分析
- ✅ 性别差异分析
- ✅ 单项成绩分析
- ✅ 数据导出功能

## 🛡️ 安全特性

### 🔒 认证安全
- **密码加密**：bcrypt哈希算法
- **JWT认证**：安全的令牌机制
- **会话管理**：令牌过期和刷新
- **权限控制**：基于角色的访问控制

### 🌐 网络安全
- **CORS配置**：跨域请求控制
- **HTTPS支持**：SSL/TLS加密传输
- **安全头部**：XSS、CSRF防护
- **输入验证**：防止注入攻击

### 📋 数据安全
- **数据加密**：敏感信息加密存储
- **备份机制**：定期数据备份
- **审计日志**：操作记录追踪
- **访问控制**：细粒度权限管理

## 📊 服务访问

| 服务 | 地址 | 说明 |
|------|------|------|
| 🏠 主应用 | http://localhost | 完整的Web应用 |
| 🔧 API接口 | http://localhost/api | 后端API服务 |
| 📚 API文档 | http://localhost/api/docs | Swagger接口文档 |
| 📊 监控面板 | http://localhost:3001 | Grafana监控面板 |
| 🗄️ 数据库 | localhost:5432 | PostgreSQL数据库 |

## 🔧 开发指南

### 🛠️ 本地开发环境

```bash
# 后端开发
cd backend
pip install -r requirements.txt
python init_db.py
python simple_fastapi.py

# 前端开发
cd frontend
npm install
npm run dev
```

### 🧪 测试

```bash
# 系统测试
python test_system.py

# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm test
```

### 📦 构建部署

```bash
# 生产环境构建
docker compose -f docker-compose.production.yml build

# 启动生产环境
docker compose -f docker-compose.production.yml up -d
```

## 📚 文档资源

- 📖 **[生产部署指南](README_PRODUCTION.md)** - 详细的部署说明
- 📊 **[系统状态报告](SYSTEM_STATUS.md)** - 完整的功能清单
- 🎉 **[交付总结](DELIVERY_SUMMARY.md)** - 项目改进成果
- 🔧 **[快速开始指南](README_QUICK_START.md)** - 快速上手教程
- 📋 **[改进进度](PRODUCTION_READY_TODO.md)** - 开发进度追踪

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

# 数据备份
docker compose -f docker-compose.production.yml exec postgres \
  pg_dump -U sports_user sports_db > backup_$(date +%Y%m%d).sql
```

### 📊 监控指标

- **系统性能**：CPU、内存、磁盘使用率
- **应用指标**：API响应时间、错误率
- **数据库性能**：连接数、查询时间
- **用户活动**：登录次数、功能使用统计

## 🆘 故障排除

### 常见问题

#### 1. 端口占用
```bash
# 检查端口占用
netstat -tulpn | grep :80
# 或者修改 docker-compose.production.yml 中的端口配置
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
# 检查数据库日志
docker compose logs postgres
# 重启数据库
docker compose restart postgres
```

更多问题请参考 [生产部署指南](README_PRODUCTION.md) 中的故障排除章节。

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目！

### 🔄 开发流程
1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和用户！

---

## 🎊 项目亮点

### 🏆 技术优势
- **现代化架构**：采用最新的技术栈和最佳实践
- **生产就绪**：完整的生产环境配置和部署方案
- **安全可靠**：企业级安全防护和数据保护
- **高性能**：优化的数据库查询和缓存机制
- **可扩展**：模块化设计，易于功能扩展

### 🎯 业务价值
- **提升效率**：自动化的数据管理和统计分析
- **降低成本**：减少人工录入和统计工作量
- **数据驱动**：科学的数据分析支持决策
- **用户友好**：直观的界面设计和操作流程
- **移动支持**：响应式设计适配各种设备
- **安全可靠**：企业级安全防护和权限控制
- **功能完整**：文件管理、数据导出、模板下载
- **性能优异**：API限流、缓存优化、异步处理

### 🚀 部署优势
- **一键部署**：Docker容器化，部署简单快捷
- **运维友好**：完整的监控和日志系统
- **文档完善**：详细的部署和使用文档
- **小白友好**：适合非技术人员部署使用
- **生产稳定**：经过充分测试的稳定版本

---

**🎉 立即开始使用体育教学辅助系统，让学校体育管理更加高效！**

[![Deploy](https://img.shields.io/badge/Deploy-Now-success.svg)](https://github.com/jigu1688/sporttools-kiro/archive/refs/heads/master.zip)
[![Documentation](https://img.shields.io/badge/Docs-Read-blue.svg)](README_PRODUCTION.md)
[![Demo](https://img.shields.io/badge/Demo-Try-orange.svg)](http://localhost)