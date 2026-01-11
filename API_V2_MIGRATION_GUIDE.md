# API v2 迁移指南

## 概述

API v2 采用了全新的路由分类结构，按业务模块组织API端点，提供更清晰的架构和更好的可维护性。

## 路由结构对比

### v1 路由结构（现有）
```
/api/v1/
├── auth/           # 认证 + 用户管理（混合）
│   ├── login
│   ├── register
│   ├── me
│   ├── users       # 用户列表（管理员功能）
│   └── ...
├── users/          # 用户管理（重复功能）
├── students/       # 学生管理
└── classes/        # 班级管理
```

### v2 路由结构（新设计）
```
/api/v2/
├── auth/           # 纯认证功能
│   ├── login
│   ├── register
│   ├── logout
│   ├── refresh
│   ├── me
│   └── change-password
├── admin/          # 管理员专用功能
│   ├── users/      # 用户管理
│   └── system/     # 系统管理
├── academic/       # 学术管理
│   ├── students/   # 学生管理
│   └── classes/    # 班级管理
└── sports/         # 体育管理
    ├── tests/      # 体测管理
    ├── scores/     # 成绩管理
    └── standards/  # 标准管理
```

## 详细迁移映射

### 认证相关 API

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| `POST /api/v1/auth/login` | `POST /api/v2/auth/login` | 用户登录 |
| `POST /api/v1/auth/register` | `POST /api/v2/auth/register` | 用户注册 |
| `POST /api/v1/auth/logout` | `POST /api/v2/auth/logout` | 用户登出 |
| `GET /api/v1/auth/me` | `GET /api/v2/auth/me` | 获取当前用户信息 |
| `PUT /api/v1/auth/me` | `PUT /api/v2/auth/me` | 更新当前用户信息 |
| `POST /api/v1/auth/change-password` | `POST /api/v2/auth/change-password` | 修改密码 |
| ❌ 无 | `POST /api/v2/auth/refresh` | 刷新令牌（新增） |

### 用户管理 API（管理员专用）

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| `GET /api/v1/auth/users` | `GET /api/v2/admin/users/` | 获取用户列表 |
| `POST /api/v1/users/` | `POST /api/v2/admin/users/` | 创建用户 |
| `GET /api/v1/users/{id}` | `GET /api/v2/admin/users/{id}` | 获取用户详情 |
| `PUT /api/v1/users/{id}` | `PUT /api/v2/admin/users/{id}` | 更新用户信息 |
| `DELETE /api/v1/users/{id}` | `DELETE /api/v2/admin/users/{id}` | 删除用户 |
| `PUT /api/v1/auth/users/{id}/role` | `PUT /api/v2/admin/users/{id}/role` | 更新用户角色 |
| ❌ 无 | `PUT /api/v2/admin/users/{id}/status` | 切换用户状态（新增） |
| ❌ 无 | `POST /api/v2/admin/users/{id}/reset-password` | 重置用户密码（新增） |

### 系统管理 API（管理员专用）

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| `GET /info` | `GET /api/v2/admin/system/info` | 获取系统信息 |
| `GET /health` | `GET /api/v2/admin/system/health` | 系统健康检查 |
| ❌ 无 | `GET /api/v2/admin/system/logs` | 获取系统日志（新增） |
| ❌ 无 | `POST /api/v2/admin/system/backup` | 创建系统备份（新增） |
| ❌ 无 | `GET /api/v2/admin/system/backups` | 列出系统备份（新增） |
| ❌ 无 | `POST /api/v2/admin/system/maintenance` | 切换维护模式（新增） |
| ❌ 无 | `GET /api/v2/admin/system/statistics` | 获取系统统计（新增） |

### 学生管理 API

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| `GET /api/v1/students/` | `GET /api/v2/academic/students/` | 获取学生列表 |
| `POST /api/v1/students/` | `POST /api/v2/academic/students/` | 创建学生 |
| `GET /api/v1/students/{id}` | `GET /api/v2/academic/students/{id}` | 获取学生详情 |
| `PUT /api/v1/students/{id}` | `PUT /api/v2/academic/students/{id}` | 更新学生信息 |
| `DELETE /api/v1/students/{id}` | `DELETE /api/v2/academic/students/{id}` | 删除学生 |
| `POST /api/v1/students/batch-import` | `POST /api/v2/academic/students/batch-import` | 批量导入学生 |
| `GET /api/v1/students/{id}/classes` | `GET /api/v2/academic/students/{id}/classes` | 获取学生班级历史 |
| `POST /api/v1/students/{id}/classes` | `POST /api/v2/academic/students/{id}/classes` | 分配学生到班级 |

### 班级管理 API

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| `GET /api/v1/classes/` | `GET /api/v2/academic/classes/` | 获取班级列表 |
| `POST /api/v1/classes/` | `POST /api/v2/academic/classes/` | 创建班级 |
| `GET /api/v1/classes/{id}` | `GET /api/v2/academic/classes/{id}` | 获取班级详情 |
| `PUT /api/v1/classes/{id}` | `PUT /api/v2/academic/classes/{id}` | 更新班级信息 |
| `DELETE /api/v1/classes/{id}` | `DELETE /api/v2/academic/classes/{id}` | 删除班级 |
| `GET /api/v1/classes/code/{code}` | `GET /api/v2/academic/classes/code/{code}` | 根据编码获取班级 |
| `GET /api/v1/classes/{id}/students` | `GET /api/v2/academic/classes/{id}/students` | 获取班级学生 |
| `GET /api/v1/classes/codes/*` | `GET /api/v2/academic/classes/codes/*` | 班级编码工具 |

### 体育管理 API（新增模块）

| v1 路径 | v2 路径 | 说明 |
|---------|---------|------|
| ❌ 无 | `GET /api/v2/sports/tests/` | 获取体测记录列表（新增） |
| ❌ 无 | `POST /api/v2/sports/tests/` | 创建体测记录（新增） |
| ❌ 无 | `GET /api/v2/sports/tests/{id}` | 获取体测记录详情（新增） |
| ❌ 无 | `PUT /api/v2/sports/tests/{id}` | 更新体测记录（新增） |
| ❌ 无 | `DELETE /api/v2/sports/tests/{id}` | 删除体测记录（新增） |
| ❌ 无 | `POST /api/v2/sports/tests/batch-import` | 批量导入体测成绩（新增） |
| ❌ 无 | `GET /api/v2/sports/tests/statistics/summary` | 获取体测统计（新增） |
| ❌ 无 | `GET /api/v2/sports/tests/standards/national` | 获取国家标准（新增） |

## v2 新特性

### 1. 更清晰的权限控制
- 认证模块只处理认证相关功能
- 管理员功能统一在 `admin` 模块下
- 每个模块都有明确的权限要求

### 2. 改进的错误处理
- 统一的错误响应格式
- 更详细的错误信息
- 更好的HTTP状态码使用

### 3. 新增功能
- 令牌刷新机制
- 系统管理功能（日志、备份、维护模式）
- 体育管理模块
- 更完善的统计功能

### 4. 更好的文档结构
- 按模块分组的API文档
- 更清晰的标签系统
- 详细的端点描述

## 迁移步骤

### 阶段1：测试v2 API
1. 启动后端服务
2. 运行测试脚本：`python test_api_v2.py`
3. 验证所有v2端点正常工作

### 阶段2：前端适配
1. 创建v2 API服务层
2. 逐步迁移前端组件到v2 API
3. 保持v1作为备用

### 阶段3：完全迁移
1. 所有前端功能使用v2 API
2. 移除v1 API依赖
3. 更新文档和部署脚本

## 兼容性说明

- v1 和 v2 API 可以同时运行
- 数据库结构保持不变
- 认证令牌在两个版本间通用
- 可以逐步迁移，无需一次性切换

## 测试建议

1. **功能测试**：确保所有业务功能正常
2. **性能测试**：对比v1和v2的性能表现
3. **安全测试**：验证权限控制和数据安全
4. **兼容性测试**：确保v1和v2可以并存

## 注意事项

1. **路径变更**：前端需要更新所有API调用路径
2. **权限变更**：某些功能移到了管理员模块，需要相应权限
3. **响应格式**：大部分保持不变，但某些端点可能有细微调整
4. **新功能**：可以利用v2的新功能改进用户体验

## 支持

如果在迁移过程中遇到问题，请：
1. 查看API文档：`http://localhost:8000/docs`
2. 运行测试脚本验证功能
3. 检查日志文件获取详细错误信息