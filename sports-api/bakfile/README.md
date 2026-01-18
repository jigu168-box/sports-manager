# 归档文件说明

本文件夹包含已归档的测试文件、备份文件和临时脚本。

## 归档时间
2026-01-15

## 归档内容

### 测试文件 (test_*.py)
- 各种单元测试和集成测试文件
- 属性测试文件
- API测试文件
- 总计约40个测试文件

### 备份文件 (*.backup_*)
- 数据库管理器备份
- 配置文件备份
- 文档备份
- 总计约15个备份文件

### 临时/调试文件
- simple_*.py - 简化版服务器
- debug_*.py - 调试脚本
- demo_*.py - 演示脚本
- diagnose*.py - 诊断脚本
- minimal_*.py - 最小化测试

### 数据库维护脚本
- check_*.py - 数据库检查脚本
- fix_*.py - 数据库修复脚本
- create_*.py - 数据库初始化脚本
- add_*.py - 字段添加脚本
- migrate_*.py - 数据迁移脚本
- analyze_*.py - 数据分析脚本
- init_*.py - 初始化脚本
- import_*.py - 数据导入脚本

## 保留的主要文件

在 sports-api 根目录保留的核心文件：

### 服务器文件
- `complete_server.py` - 主服务器（推荐使用）
- `main.py` - 备用服务器入口

### 核心模块
- `models.py` - 数据库模型
- `schemas.py` - Pydantic模式
- `crud.py` - CRUD操作
- `auth.py` - 认证模块
- `database.py` - 数据库连接
- `config.py` - 配置文件
- `scoring_rules.py` - 评分规则

### 其他重要文件
- `requirements.txt` - Python依赖
- `Dockerfile` - Docker配置
- `sports_teaching.db` - 数据库文件

### 目录结构
- `routes/` - API路由
- `middleware/` - 中间件
- `services/` - 业务服务
- `utils/` - 工具函数
- `migrations/` - 数据库迁移
- `logs/` - 日志文件
- `uploads/` - 上传文件

## 恢复文件

如果需要恢复某个文件，可以从本文件夹复制回 sports-api 根目录：

```bash
# 恢复单个文件
copy bakfile\<filename> .

# 恢复所有测试文件
copy bakfile\test_*.py .
```

## 清理建议

如果确认不再需要这些文件，可以：

1. **保留测试文件**：测试文件可能在未来有用
2. **删除备份文件**：如果已有版本控制，备份文件可以删除
3. **删除临时文件**：simple_*, debug_*, demo_* 等可以安全删除

## 注意事项

- 本文件夹中的文件已不再被主程序使用
- 删除这些文件不会影响系统正常运行
- 建议定期清理，但保留最近的测试文件
- 如果不确定某个文件的用途，请保留它

## 文件统计

- 总归档文件数：87
- 测试文件：~40
- 备份文件：~15
- 维护脚本：~25
- 其他临时文件：~7
