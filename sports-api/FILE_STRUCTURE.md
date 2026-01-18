# Sports-API 文件结构说明

## 目录结构

```
sports-api/
├── bakfile/                    # 归档文件夹（测试、备份、临时文件）
├── logs/                       # 日志文件
├── middleware/                 # 中间件
├── migrations/                 # 数据库迁移
├── routes/                     # API路由
├── services/                   # 业务服务
├── tests/                      # 测试文件（如果有）
├── uploads/                    # 上传文件
└── utils/                      # 工具函数
```

## 核心文件

### 服务器入口
| 文件 | 说明 | 推荐 |
|------|------|------|
| `complete_server.py` | 完整服务器（端口8000） | ⭐ 推荐使用 |
| `main.py` | 主服务器入口 | 备用 |
| `stable_server.py` | 稳定版服务器 | 备用 |
| `start_server.py` | 启动脚本 | - |
| `start.py` | 启动脚本 | - |

**推荐启动方式**：
```bash
python complete_server.py
```

### 数据模型
| 文件 | 说明 |
|------|------|
| `models.py` | 核心数据模型（学生、班级、体测等） |
| `models_sports_meet.py` | 运动会相关模型 |
| `models_national_standards.py` | 国家标准相关模型 |
| `schemas.py` | Pydantic数据模式 |
| `schemas_sports_meet.py` | 运动会数据模式 |

### 业务逻辑
| 文件 | 说明 |
|------|------|
| `crud.py` | 核心CRUD操作 |
| `crud_sports_meet.py` | 运动会CRUD操作 |
| `auth.py` | 认证和授权 |
| `scoring_rules.py` | 体测评分规则 |

### 数据库
| 文件 | 说明 |
|------|------|
| `database.py` | 数据库连接和会话管理 |
| `database_manager.py` | 数据库管理工具 |
| `database_optimized.py` | 优化的数据库操作 |
| `sports_teaching.db` | SQLite数据库文件 |

### 配置和工具
| 文件 | 说明 |
|------|------|
| `config.py` | 配置文件 |
| `base.py` | 基础类和配置 |
| `error_handler.py` | 错误处理 |
| `data_validator.py` | 数据验证 |

### 服务层
| 文件 | 说明 |
|------|------|
| `display_service.py` | 显示服务 |
| `unified_import_service.py` | 统一导入服务 |
| `backup_manager.py` | 备份管理 |
| `safe_delete_manager.py` | 安全删除管理 |

### 中间件和工具
| 文件 | 说明 |
|------|------|
| `async_processing.py` | 异步处理 |
| `cache_system.py` | 缓存系统 |
| `task_manager.py` | 任务管理 |
| `performance_optimizer.py` | 性能优化 |
| `smart_field_mapper.py` | 智能字段映射 |

### 配置文件
| 文件 | 说明 |
|------|------|
| `requirements.txt` | Python依赖包 |
| `Dockerfile` | Docker配置 |
| `Dockerfile.production` | 生产环境Docker配置 |
| `.env` | 环境变量（如果有） |

## 路由结构

```
routes/
├── v1/                         # V1版本API
│   └── ...
└── v2/                         # V2版本API（推荐）
    ├── main.py                 # V2主路由
    ├── auth/                   # 认证路由
    ├── academic/               # 学术管理路由
    ├── sports/                 # 体育管理路由
    └── ...
```

## 中间件

```
middleware/
├── auth_integration.py         # 认证集成
├── pagination.py               # 分页
├── cache.py                    # 缓存
├── async_processor.py          # 异步处理
└── ...
```

## 服务层

```
services/
├── national_standards_service.py  # 国家标准服务
└── ...
```

## 归档文件

所有测试文件、备份文件、临时脚本已移至 `bakfile/` 文件夹：
- 测试文件：test_*.py
- 备份文件：*.backup_*
- 临时文件：simple_*, debug_*, demo_*
- 维护脚本：check_*, fix_*, create_*, migrate_*

详见：`bakfile/README.md`

## 启动服务

### 开发环境
```bash
# 方法1：使用complete_server.py（推荐）
python complete_server.py

# 方法2：使用uvicorn
python -m uvicorn complete_server:app --host 0.0.0.0 --port 8000 --reload

# 方法3：使用main.py
python main.py
```

### 生产环境
```bash
# 使用Docker
docker-compose up -d

# 或使用uvicorn（多进程）
uvicorn complete_server:app --host 0.0.0.0 --port 8000 --workers 4
```

## API文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 数据库管理

### 查看数据库
```bash
# 使用SQLite命令行
sqlite3 sports_teaching.db

# 或使用Python
python -c "from database import engine; print(engine.table_names())"
```

### 备份数据库
```bash
# 复制数据库文件
copy sports_teaching.db sports_teaching.db.backup

# 或使用backup_manager
python -c "from backup_manager import BackupManager; BackupManager().create_backup()"
```

## 依赖安装

```bash
# 安装所有依赖
pip install -r requirements.txt

# 或使用虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 常见问题

### Q: 应该使用哪个服务器文件？
A: 推荐使用 `complete_server.py`，它是最完整和稳定的版本。

### Q: 如何修改端口？
A: 编辑 `complete_server.py`，修改 `uvicorn.run()` 中的 `port` 参数。

### Q: 数据库文件在哪里？
A: `sports_teaching.db` 在 sports-api 根目录。

### Q: 如何添加新的API路由？
A: 在 `routes/v2/` 目录下创建新的路由文件，然后在 `routes/v2/main.py` 中注册。

### Q: bakfile文件夹可以删除吗？
A: 可以，但建议保留测试文件以备将来使用。

## 维护建议

1. **定期备份数据库**：使用 backup_manager.py
2. **查看日志**：检查 logs/ 目录
3. **更新依赖**：定期运行 `pip install -U -r requirements.txt`
4. **清理归档**：定期清理 bakfile/ 中不需要的文件
5. **代码审查**：使用 pylint 或 flake8 检查代码质量

## 相关文档

- `bakfile/README.md` - 归档文件说明
- `api_student_guide.md` - 学生API使用指南
- `NATIONAL_STANDARD_COMPLIANCE_TEST_SUMMARY.md` - 国家标准合规测试
- `SCORE_CALCULATION_ACCURACY_TEST_SUMMARY.md` - 评分计算准确性测试
