# 项目脚本说明

## 国家标准评分系统相关

### 核心脚本（保留）

#### 1. `fix_test_items_official.py`
**用途**: 初始化国家标准测试项目
- 根据官方标准创建212个测试项目
- 设置正确的权重和项目分类
- 只需运行一次（数据库初始化时）

**使用场景**: 
- 首次部署系统
- 重置测试项目数据

#### 2. `import_scoring_tables.py`
**用途**: 导入官方评分标准
- 从CSV文件导入完整评分表
- 包含优秀、良好、及格三个等级
- 覆盖所有212个测试项目

**使用场景**:
- 首次部署系统
- 更新评分标准

#### 3. `verify_scoring_data.py`
**用途**: 验证评分数据完整性
- 检查所有项目是否有评分标准
- 显示示例数据
- 统计覆盖率

**使用场景**:
- 数据导入后验证
- 日常数据检查

#### 4. `test_scoring_api.py`
**用途**: 测试评分API接口
- 验证API返回数据正确性
- 检查评分标准是否正确加载
- 测试前端数据源

**使用场景**:
- API开发调试
- 系统集成测试

### 文档文件

#### `SCORING_SYSTEM_COMPLETE.md`
完整的评分系统文档，包括：
- 系统概述
- 测试项目配置
- 评分标准说明
- 评分规则系统
- 技术说明

#### `sports-api/scoring_rules.py`
评分规则模块，包含：
- 总分计算规则
- 附加分规则
- 等级评定规则
- 毕业成绩计算
- 评优评奖规则

## 使用流程

### 首次部署
```bash
# 1. 初始化测试项目
python fix_test_items_official.py

# 2. 导入评分标准
python import_scoring_tables.py

# 3. 验证数据
python verify_scoring_data.py

# 4. 测试API
python test_scoring_api.py
```

### 日常维护
```bash
# 验证数据完整性
python verify_scoring_data.py

# 测试API功能
python test_scoring_api.py
```

## 已删除的脚本

以下脚本已被删除（功能已被上述脚本替代）：
- `fix_test_items_correct.py` - 旧版测试项目修复脚本
- `add_scoring_criteria.py` - 旧版评分标准添加脚本
- `add_complete_test_items.py` - 旧版测试项目添加脚本
- `check_weights.py` - 临时检查脚本
- `query_test_items.py` - 旧版查询脚本
- `check_standards_db.py` - 旧版数据库检查脚本
- `test_standards_api.py` - 旧版API测试脚本
- `test_national_standards_api.py` - 旧版国家标准API测试脚本

## 注意事项

1. **数据库备份**: 运行初始化脚本前请备份数据库
2. **运行顺序**: 必须先运行 `fix_test_items_official.py`，再运行 `import_scoring_tables.py`
3. **CSV文件**: 确保 `国家学生体质健康标准/评分表/` 目录下的CSV文件完整
4. **API服务**: 测试API前确保后端服务已启动（端口8002）

## 相关文件位置

```
项目根目录/
├── fix_test_items_official.py          # 测试项目初始化
├── import_scoring_tables.py            # 评分标准导入
├── verify_scoring_data.py              # 数据验证
├── test_scoring_api.py                 # API测试
├── SCORING_SYSTEM_COMPLETE.md          # 系统文档
├── sports-api/
│   ├── scoring_rules.py                # 评分规则模块
│   └── sports_teaching.db              # 数据库
└── 国家学生体质健康标准/
    ├── 国家标准说明.txt                # 官方标准说明
    └── 评分表/                         # 官方评分表CSV文件
        ├── 国家学生体质健康标准-评分表_表1-1男生体重指数（BMI）单项评分表.csv
        ├── 国家学生体质健康标准-评分表_表1-2女生体重指数（BMI）单项评分表单位（千克 米2）.csv
        └── ... (其他评分表)
```
