# 🚀 V1到V2迁移工具套件

这是一套完整的V1到V2系统迁移工具，提供自动化迁移、监控、回滚和状态检查功能。

## 📋 工具概览

### 核心工具

| 工具 | 文件 | 功能 |
|------|------|------|
| **迁移管理器** | `migration_manager.py` | 统一管理所有迁移工具 |
| **迁移执行器** | `migration_tools/execute_migration.py` | 自动化执行迁移步骤 |
| **状态检查器** | `migration_tools/migration_status_checker.py` | 检查系统和迁移状态 |
| **监控工具** | `migration_tools/migration_monitor.py` | 实时监控系统状态 |
| **回滚工具** | `migration_tools/migration_rollback.py` | 备份和回滚功能 |

### 验证工具

| 工具 | 文件 | 功能 |
|------|------|------|
| **API验证器** | `migration_tools/test_v2_api_complete_verification.py` | 验证V2 API完整性 |
| **兼容性测试** | `migration_tools/test_migration_compatibility.py` | 测试V1/V2兼容性 |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests psutil
```

### 2. 检查系统状态

```bash
# 检查当前系统状态
python migration_manager.py status

# 检查迁移前提条件
python migration_manager.py check-prereq
```

### 3. 执行完整迁移

```bash
# 验证系统准备情况
python migration_manager.py verify

# 创建备份
python migration_manager.py backup --description "V1到V2迁移前备份"

# 执行迁移
python migration_manager.py migrate

# 检查迁移结果
python migration_manager.py status
```

### 4. 交互模式（推荐新手使用）

```bash
python migration_manager.py interactive
```

## 📖 详细使用指南

### 迁移管理器 (migration_manager.py)

这是主要的管理工具，提供统一的命令行界面。

#### 基本命令

```bash
# 显示帮助
python migration_manager.py

# 检查前提条件
python migration_manager.py check-prereq

# 验证系统状态
python migration_manager.py verify

# 创建备份
python migration_manager.py backup --description "我的备份"

# 执行迁移
python migration_manager.py migrate

# 检查状态
python migration_manager.py status

# 回滚到V1
python migration_manager.py rollback

# 紧急回滚
python migration_manager.py emergency

# 启动监控
python migration_manager.py monitor

# 列出备份
python migration_manager.py list-backups
```

#### 高级选项

```bash
# 从特定步骤开始迁移
python migration_manager.py migrate --start-from migrate_dashboard

# 试运行迁移（不实际执行）
python migration_manager.py migrate --dry-run

# 交互模式
python migration_manager.py interactive
```

### 迁移步骤说明

迁移过程分为以下阶段：

#### 第一阶段：基础设施准备
1. **verify_v2_api** - 验证V2 API完整性
2. **test_compatibility** - 测试V1/V2兼容性
3. **create_backup** - 创建迁移前备份
4. **start_monitoring** - 启动迁移监控

#### 第二阶段：认证模块迁移
5. **migrate_auth_config** - 迁移认证配置
6. **migrate_login_page** - 迁移登录页面

#### 第三阶段：系统管理迁移
7. **migrate_dashboard** - 迁移仪表板

#### 第四阶段：用户管理迁移
8. **migrate_user_management** - 迁移用户管理

#### 第五阶段：学生管理迁移
9. **migrate_student_management** - 迁移学生管理

#### 第六阶段：班级管理迁移
10. **migrate_class_management** - 迁移班级管理

#### 第七阶段：新功能集成
11. **integrate_new_features** - 集成V2新功能

#### 第八阶段：测试和验证
12. **final_testing** - 最终测试和验证

#### 第九阶段：清理和文档
13. **cleanup_and_docs** - 清理和文档更新

### 独立工具使用

#### V2 API验证器

```bash
python migration_tools/test_v2_api_complete_verification.py
```

验证所有V2 API端点是否正常工作，生成详细报告。

#### 兼容性测试器

```bash
python migration_tools/test_migration_compatibility.py
```

测试V1和V2之间的数据一致性和API兼容性。

#### 迁移监控器

```bash
python migration_tools/migration_monitor.py
```

实时监控系统状态，记录性能指标和事件。

#### 状态检查器

```bash
python migration_tools/migration_status_checker.py
```

检查当前系统状态，分析迁移进度和问题。

#### 回滚工具

```bash
# 创建备份
python migration_tools/migration_rollback.py backup --description "我的备份"

# 列出备份
python migration_tools/migration_rollback.py list

# 恢复备份
python migration_tools/migration_rollback.py restore --timestamp 20260112_143000

# 快速回滚到V1
python migration_tools/migration_rollback.py rollback

# 紧急回滚
python migration_tools/migration_rollback.py emergency

# 清理旧备份
python migration_tools/migration_rollback.py cleanup --keep 5
```

#### 迁移执行器

```bash
# 执行完整迁移
python migration_tools/execute_migration.py

# 从特定步骤开始
python migration_tools/execute_migration.py --start-from migrate_dashboard

# 试运行
python migration_tools/execute_migration.py --dry-run

# 列出所有步骤
python migration_tools/execute_migration.py --list-steps
```

## 📊 报告和日志

### 生成的报告文件

所有报告都保存在 `migration_reports/` 目录下：

- `v2_api_verification_report.md` - V2 API验证报告
- `compatibility_test_report.md` - 兼容性测试报告
- `migration_execution_report.json` - 迁移执行报告
- `system_status_report.md` - 系统状态报告
- `monitoring_report.json` - 监控数据报告

### 日志文件

- 控制台输出：实时显示操作进度
- 文件日志：详细记录在各工具的日志中
- 监控数据库：`migration_monitor.db` 存储监控历史

## 🔧 故障排除

### 常见问题

#### 1. 认证失败
```
错误: 认证失败，无法继续验证
解决: 检查管理员账户 admin/admin123 是否存在
```

#### 2. 后端服务不可用
```
错误: 无法连接到后端服务
解决: 确保后端服务在 http://localhost:8001 运行
```

#### 3. Python包缺失
```
错误: 缺少Python包: requests, psutil
解决: pip install requests psutil
```

#### 4. 迁移步骤失败
```
错误: 关键步骤失败
解决: 选择 (r)回滚 或查看详细错误信息后修复
```

### 紧急情况处理

#### 系统无法访问
```bash
# 立即紧急回滚
python migration_manager.py emergency
```

#### 迁移卡住
```bash
# 停止当前迁移，检查状态
python migration_manager.py status

# 从失败的步骤重新开始
python migration_manager.py migrate --start-from <失败的步骤>
```

#### 数据丢失风险
```bash
# 立即创建备份
python migration_manager.py backup --description "紧急备份"

# 恢复到最近的备份
python migration_tools/migration_rollback.py restore
```

## 📈 监控和性能

### 监控指标

- **CPU使用率**: 系统CPU占用情况
- **内存使用率**: 系统内存占用情况
- **API响应时间**: 各API端点响应速度
- **API成功率**: API调用成功率
- **活跃连接数**: 网络连接数量

### 告警阈值

- CPU使用率 > 80%
- 内存使用率 > 85%
- 磁盘使用率 > 90%
- API响应时间 > 5秒
- API成功率 < 95%

### 性能优化建议

1. **监控期间避免其他重负载操作**
2. **确保足够的磁盘空间用于备份**
3. **在低峰期执行迁移**
4. **定期清理旧的备份和日志**

## 🔒 安全考虑

### 备份安全

- 备份文件包含敏感配置信息
- 建议加密存储备份文件
- 定期清理过期备份

### 网络安全

- 迁移过程中保持防火墙设置
- 确保只有授权用户可以执行迁移
- 监控异常网络活动

### 数据安全

- 迁移前验证数据完整性
- 使用事务确保数据一致性
- 保留多个备份版本

## 📞 支持和帮助

### 获取帮助

```bash
# 显示主帮助
python migration_manager.py

# 显示工具特定帮助
python migration_tools/execute_migration.py --help
```

### 日志分析

查看详细日志以诊断问题：

1. 控制台输出 - 实时状态
2. 报告文件 - 详细结果
3. 监控数据库 - 历史数据

### 联系支持

如果遇到无法解决的问题：

1. 收集相关日志和报告文件
2. 记录具体的错误信息
3. 描述执行的操作步骤
4. 提供系统环境信息

## 🎯 最佳实践

### 迁移前准备

1. **充分测试**: 在测试环境先执行完整迁移
2. **备份策略**: 创建多个备份点
3. **时间规划**: 选择合适的维护窗口
4. **团队协调**: 确保相关人员了解迁移计划

### 迁移过程中

1. **实时监控**: 密切关注系统状态
2. **分阶段执行**: 不要跳过验证步骤
3. **及时响应**: 遇到问题立即处理
4. **记录问题**: 详细记录遇到的问题和解决方案

### 迁移后验证

1. **功能测试**: 验证所有功能正常
2. **性能测试**: 确认性能符合预期
3. **用户验收**: 获得用户确认
4. **文档更新**: 更新相关文档

---

*工具版本: 1.0*
*最后更新: 2026-01-12*
*适用系统: 体育教学辅助系统 V1→V2 迁移*