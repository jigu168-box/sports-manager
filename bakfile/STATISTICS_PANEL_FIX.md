# 统计面板数据修复完成

## 问题描述

用户发现成绩管理页面的统计面板显示的优秀率和良好率与实际数据不符：
- **前端显示**：六年级优秀率 48.6%（70人）
- **实际数据**：六年级优秀率 97.9%（141人）

## 根本原因

`PhysicalTest` 模型缺少 `composite_score` 和 `bonus_score` 字段定义，导致API无法正确读取综合分。

虽然数据库表中存在这两个字段：
- `bonus_score`：加分（如跳绳、引体向上等加分项目）
- `composite_score`：综合分（标准分 + 加分）

但是 SQLAlchemy 模型中没有定义这些字段，导致：
1. API 查询时无法访问 `record.composite_score`
2. `hasattr(record, 'composite_score')` 返回 False
3. 降级使用 `total_score`（标准分），而不是综合分
4. 统计结果基于标准分而非综合分，导致数据不准确

## 修复方案

### 1. 更新 PhysicalTest 模型

**文件**: `sports-api/models.py`

**修改前**:
```python
# 评分和等级
total_score = Column(Float, comment="总分")
grade = Column(String(10), comment="等级(A/B/C/D)")
```

**修改后**:
```python
# 评分和等级
total_score = Column(Float, comment="总分（标准分）")
bonus_score = Column(Float, default=0, comment="加分")
composite_score = Column(Float, comment="综合分（标准分+加分）")
grade = Column(String(10), comment="等级(A/B/C/D)")
```

### 2. 重启后端服务

修改模型后需要重启后端服务以加载新的模型定义：

```bash
# 停止现有进程
taskkill /F /PID <PID>

# 启动后端
cd sports-api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 验证结果

### API 测试

**六年级统计**:
```json
{
  "success": true,
  "data": {
    "tested": 144,
    "excellentRate": 97.9,
    "goodRate": 2.1,
    "gradeDistribution": {
      "优秀": 141,
      "良好": 3,
      "及格": 0,
      "不及格": 0
    }
  }
}
```

**全校统计**:
```json
{
  "success": true,
  "data": {
    "tested": 816,
    "excellentRate": 73.4,
    "goodRate": 19.7,
    "gradeDistribution": {
      "优秀": 599,
      "良好": 161,
      "及格": 51,
      "不及格": 5
    }
  }
}
```

### 数据库验证

```sql
-- 六年级统计
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN composite_score >= 90 THEN 1 ELSE 0 END) as excellent,
    SUM(CASE WHEN composite_score >= 80 AND composite_score < 90 THEN 1 ELSE 0 END) as good
FROM physical_tests pt
JOIN classes c ON pt.class_id = c.id
WHERE c.grade = '六年级' AND pt.test_date IS NOT NULL;

-- 结果: 144人已测，141人优秀(97.9%)，3人良好(2.1%)
```

## 统计计算逻辑

### 等级划分标准

基于**综合分**（composite_score = total_score + bonus_score）：

| 等级 | 分数范围 | 说明 |
|------|----------|------|
| 优秀 | ≥90分 | 综合分达到90分及以上 |
| 良好 | 80-89分 | 综合分在80分到89分之间 |
| 及格 | 60-79分 | 综合分在60分到79分之间 |
| 不及格 | <60分 | 综合分低于60分 |

### 计算公式

```python
# 优先使用composite_score，如果没有则使用total_score
score = record.composite_score if hasattr(record, 'composite_score') and record.composite_score else record.total_score

# 统计各等级人数
if score >= 90:
    excellent_count += 1
elif score >= 80:
    good_count += 1
elif score >= 60:
    pass_count += 1
else:
    fail_count += 1

# 计算比率
excellent_rate = round((excellent_count / tested_count * 100), 1)
good_rate = round((good_count / tested_count * 100), 1)
```

## 影响范围

### 修复的功能

1. **成绩管理统计面板** (`SplitScoreManagement.jsx`)
   - 左侧统计卡片显示正确的优秀率和良好率
   - 基于综合分而非标准分

2. **API 端点** (`/api/sports/tests/statistics/overview`)
   - 返回正确的统计数据
   - 支持按年级和班级筛选

### 不受影响的功能

- 成绩计算逻辑（已经正确）
- 数据库存储（已经正确）
- 前端成绩显示（已经正确）

## 测试文件

创建了以下测试文件用于验证：

1. **check_grade6_statistics.py** - 验证数据库中的实际数据
2. **check_composite_score_column.py** - 检查数据库表结构
3. **test_statistics_api_with_auth.py** - 测试API端点（带认证）

## 总结

通过在 `PhysicalTest` 模型中添加 `composite_score` 和 `bonus_score` 字段定义，API 现在能够正确读取综合分并计算统计数据。

**修复前**：
- 六年级优秀率：48.6%（基于标准分）
- 全校优秀率：37.9%（基于标准分）

**修复后**：
- 六年级优秀率：97.9%（基于综合分）✓
- 全校优秀率：73.4%（基于综合分）✓

统计数据现在与数据库完全一致，符合国家学生体质健康标准的评分要求。

---

**修复日期**: 2026-01-16  
**修复人员**: AI Assistant  
**状态**: ✅ 已完成并验证
