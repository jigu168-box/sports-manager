# 后端代码结构分析与清理计划

## 一、当前目录结构概览

```
sports-api/
├── 核心文件 (根目录)
│   ├── main.py                    # 主入口 ✅
│   ├── config.py                  # 配置 ✅
│   ├── database.py                # 数据库连接 ✅
│   ├── auth.py                    # 认证模块 ✅
│   ├── models.py                  # 数据模型 ✅
│   ├── models_sports_meet.py      # 运动会模型 ✅
│   ├── models_national_standards.py # 国标模型 ✅
│   ├── schemas.py                 # Pydantic模式 ✅
│   ├── schemas_sports_meet.py     # 运动会模式 ✅
│   ├── crud.py                    # 体测CRUD ✅
│   ├── crud_sports_meet.py        # 运动会CRUD ✅
│   └── requirements.txt           # 依赖 ✅
│
├── routes/                        # 路由 (42个文件)
│   ├── __init__.py
│   ├── auth.py                    # 旧版认证路由
│   ├── classes.py                 # 旧版班级路由
│   ├── students.py                # 旧版学生路由
│   ├── users.py                   # 旧版用户路由
│   ├── national_standards.py      # 旧版国标路由
│   ├── venues.py                  # 场地路由
│   └── v2/                        # V2版路由 ← 主力版本
│       ├── academic/              # 学务模块 (8个文件含备份)
│       ├── admin/                 # 管理模块 (4个文件)
│       ├── auth/                  # 认证模块 (5个文件)
│       ├── sports/                # 运动会模块 (13个文件)
│       └── main.py                # V2路由入口
│
├── services/                      # 服务层 (7个文件) ✅
├── middleware/                    # 中间件 (11个文件) ✅
├── utils/                         # 工具函数 (8个文件) ✅
├── migrations/                    # 数据库迁移 (3个文件) ✅
├── tests/                         # 测试 (3个文件) ✅
│
├── scripts/                       # 脚本目录 (51个文件！)
│   ├── 诊断脚本 (11个)
│   ├── 迁移脚本 (4个)
│   ├── 修复脚本 (1个)
│   ├── 输出文件 (10个 .txt)
│   └── maintenance/               # 维护脚本 (24个)
│
├── bakfile/                       # 备份目录 (89个文件！)
│   ├── 测试文件 (~40个)
│   ├── 备份文件 (~30个)
│   └── 迁移脚本 (~19个)
│
├── 冗余/临时文件 (根目录)
│   ├── main_optimized.py          # ❌ 优化版main（未使用）
│   ├── database_optimized.py      # ❌ 优化版database（未使用）
│   ├── stable_server.py           # ❌ 稳定服务器（未使用）
│   ├── start.py                   # ❌ 启动脚本（有start_server.py）
│   ├── start_server.py            # ❌ 另一个启动脚本
│   ├── test_*.py                  # ❌ 测试文件（应在tests/）
│   ├── debug_*.py                 # ❌ 调试文件
│   ├── read_*.py                  # ❌ 日志读取工具
│   ├── diagnose.py                # ❌ 诊断脚本（应在scripts/）
│   ├── verify_standings.py        # ❌ 验证脚本（应在scripts/）
│   ├── check_schema.py            # ❌ 检查脚本（应在scripts/）
│   ├── fix_schema.py              # ❌ 修复脚本（应在scripts/）
│   ├── add_status_column.py       # ❌ 迁移脚本（应在migrations/）
│   ├── seed_events.py             # ❌ 种子数据（应在scripts/）
│   ├── recalc_all_rankings.py     # ❌ 重算脚本（应在scripts/）
│   └── organize_files.ps1         # ❌ PowerShell组织脚本
│
├── 数据库备份文件 (根目录)
│   ├── sports_teaching.db                     # 主数据库 ✅
│   ├── sports_teaching.db.backup.20260119     # ❌ 备份
│   ├── sports_teaching_backup_20260118.db     # ❌ 备份
│   ├── sports_teaching_backup_before_score_fix.db # ❌ 备份
│   ├── school_sports.db                       # ❌ 旧数据库？
│   └── sport_tools.db                         # ❌ 旧数据库？
│
├── 输出/临时文件 (根目录)
│   ├── recalc_output.txt          # ❌ 输出文件
│   ├── test_token.txt             # ❌ 测试令牌
│   └── student_class_mapping.json # ❓ 可能有用的映射
│
└── 文档文件 (根目录)
    ├── FILE_STRUCTURE.md                              # ✅ 结构说明
    ├── NATIONAL_STANDARD_COMPLIANCE_TEST_SUMMARY.md   # ✅ 测试报告
    ├── SCORE_CALCULATION_ACCURACY_TEST_SUMMARY.md     # ✅ 测试报告
    └── api_student_guide.md                           # ✅ API指南
```

---

## 二、问题分析

### 1. 根目录文件过多 (65个文件)
| 类型 | 数量 | 说明 |
|------|------|------|
| 核心文件 | 12 | 应该保留 |
| 临时/测试文件 | 15+ | 应移动或删除 |
| 备份数据库 | 4 | 应移动到backups/ |
| 配置文件 | 5 | 应保留 |
| 文档 | 4 | 应保留或移动到docs/ |

### 2. routes/v2/academic/ 有多个备份文件
```
students.py                              # 主文件 (95KB)
students - jigu备份0115-1746.py          # ❌ 手动备份
students.py.backup                       # ❌ 备份
students.py.backup_20260113_124740       # ❌ 备份
students.py.backup_async_20260113_131658 # ❌ 备份
students.py.backup_transaction_20260113_132032 # ❌ 备份
```

### 3. scripts/ 目录有大量调试输出
```
output.txt, output2.txt, output3.txt...  # ❌ 应删除
diagnose_output.txt                      # ❌ 应删除
```

### 4. bakfile/ 目录过于臃肿 (89个文件)
- 大量过时的测试文件
- 重复的备份文件
- 应该整理或归档

### 5. 路由版本混乱
- `routes/` 下有旧版路由
- `routes/v2/` 下有新版路由
- 需要确认哪些旧版路由还在使用

---

## 三、冗余文件清单

### 3.1 根目录待删除的临时文件
```
# 测试文件
test_grade6.py
test_grade6_stats.py
test_login.py
test_score_dist.py
test_time_parse.py
test_token.txt

# 调试文件
debug_log.py

# 日志读取工具（移动到scripts/）
read_last_50.py
read_log.py
read_log_gbk.py

# 诊断脚本（移动到scripts/）
diagnose.py
verify_standings.py
check_schema.py
fix_schema.py

# 迁移脚本（移动到scripts/）
add_status_column.py
seed_events.py
recalc_all_rankings.py

# 未使用的服务器变体
main_optimized.py
database_optimized.py
stable_server.py
start.py
start_server.py

# 输出文件
recalc_output.txt
```

### 3.2 数据库备份文件（移动到backups/）
```
sports_teaching.db.backup.20260119
sports_teaching_backup_20260118.db
sports_teaching_backup_before_score_fix.db
school_sports.db          # 如果没用则删除
sport_tools.db            # 如果没用则删除
```

### 3.3 routes/v2/academic/ 备份文件
```
students - jigu备份0115-1746.py
students.py.backup
students.py.backup_20260113_124740
students.py.backup_async_20260113_131658
students.py.backup_transaction_20260113_132032
```

### 3.4 scripts/ 输出文件
```
output.txt
output2.txt
output3.txt
output4.txt
output5.txt
output6.txt
output_event.txt
output_full.txt
output_relay.txt
diagnose_output.txt
```

---

## 四、建议的目录结构

```
sports-api/
├── main.py                    # 主入口
├── config.py                  # 配置
├── database.py                # 数据库
├── auth.py                    # 认证
├── requirements.txt           # 依赖
├── Dockerfile                 # Docker配置
│
├── models/                    # 数据模型 (新建目录)
│   ├── __init__.py
│   ├── base.py
│   ├── physical_test.py       # ← 原models.py
│   ├── sports_meet.py         # ← 原models_sports_meet.py
│   └── national_standards.py  # ← 原models_national_standards.py
│
├── schemas/                   # Pydantic模式 (新建目录)
│   ├── __init__.py
│   ├── physical_test.py       # ← 原schemas.py
│   └── sports_meet.py         # ← 原schemas_sports_meet.py
│
├── crud/                      # CRUD操作 (新建目录)
│   ├── __init__.py
│   ├── physical_test.py       # ← 原crud.py
│   └── sports_meet.py         # ← 原crud_sports_meet.py
│
├── routes/
│   └── v2/                    # 主力路由
│       ├── academic/
│       ├── admin/
│       ├── auth/
│       └── sports/
│
├── services/                  # 服务层
├── middleware/                # 中间件
├── utils/                     # 工具函数
├── migrations/                # 数据库迁移
├── tests/                     # 测试
│
├── scripts/                   # 脚本 (整理后)
│   ├── maintenance/           # 维护脚本
│   ├── migrations/            # 迁移脚本
│   ├── diagnostics/           # 诊断脚本 (新建)
│   └── seeds/                 # 种子数据 (新建)
│
├── backups/                   # 备份 (新建)
│   └── databases/             # 数据库备份
│
├── docs/                      # 文档 (新建)
│   ├── FILE_STRUCTURE.md
│   └── api_guides/
│
└── archive/                   # 归档 (新建，替代bakfile)
    └── legacy_code/           # 旧代码存档
```

---

## 五、清理方案

### 方案A：最小风险清理（推荐先执行）
1. 删除根目录的测试/调试文件
2. 删除scripts/下的输出文件
3. 删除routes/v2/academic/下的备份文件
4. 移动数据库备份到backups/目录

### 方案B：中等整理
- 包含方案A的所有操作
- 创建backups/目录并移动备份
- 创建docs/目录并移动文档
- 整理scripts/目录结构

### 方案C：完整重构
- 包含方案A和B的所有操作
- 创建models/、schemas/、crud/目录
- 重构文件结构
- 删除或归档bakfile/目录

---

## 六、待删除/移动文件统计

| 类别 | 文件数 | 操作 |
|------|--------|------|
| 根目录测试文件 | 6 | 删除 |
| 根目录调试文件 | 1 | 删除 |
| 根目录临时脚本 | 12 | 移动到scripts/ |
| 根目录输出文件 | 2 | 删除 |
| 未使用的服务器变体 | 5 | 删除 |
| 数据库备份 | 4 | 移动到backups/ |
| v2/academic备份 | 5 | 删除 |
| scripts/输出文件 | 10 | 删除 |
| bakfile/整个目录 | 89 | 归档或删除 |
| **总计** | **~134** | - |

---

*分析日期：2026-01-24*
