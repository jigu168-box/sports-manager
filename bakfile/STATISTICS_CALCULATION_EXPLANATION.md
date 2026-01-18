# 成绩管理统计面板计算说明

## 统计指标

成绩管理中的统计面板显示以下指标：
- **总人数**：班级或年级的学生总数
- **已测**：已完成体测的学生数
- **优秀率**：综合分≥90分的学生占已测学生的百分比
- **良好率**：综合分在80-89分的学生占已测学生的百分比

## 计算逻辑

### 后端计算（Python）

位置：`sports-api/routes/v2/sports/tests.py` 第1040-1080行

```python
# 1. 获取已测学生记录
records = query.filter(PhysicalTest.test_date.isnot(None)).all()

# 2. 统计各等级人数
excellent_count = 0  # 优秀
good_count = 0       # 良好
pass_count = 0       # 及格
fail_count = 0       # 不及格

for record in records:
    # 优先使用composite_score（综合分），如果没有则使用total_score（标准分）
    score = record.composite_score if record.composite_score else record.total_score
    
    if score is None:
        continue
    
    # 根据分数判断等级
    if score >= 90:
        excellent_count += 1    # 优秀：≥90分
    elif score >= 80:
        good_count += 1         # 良好：80-89分
    elif score >= 60:
        pass_count += 1         # 及格：60-79分
    else:
        fail_count += 1         # 不及格：<60分

# 3. 计算比率
excellent_rate = round((excellent_count / tested_count * 100), 1)  # 优秀率
good_rate = round((good_count / tested_count * 100), 1)            # 良好率
```

### 等级划分标准

根据**综合分**（composite_score）或**标准分**（total_score）：

| 等级 | 分数范围 | 说明 |
|------|----------|------|
| 优秀 | ≥90分 | 综合分达到90分及以上 |
| 良好 | 80-89分 | 综合分在80分到89分之间 |
| 及格 | 60-79分 | 综合分在60分到79分之间 |
| 不及格 | <60分 | 综合分低于60分 |

### 优先级说明

**使用综合分（composite_score）优先**：
- 综合分 = 标准分 + 加分
- 如果学生有加分项目（如小学跳绳、初高中引体向上/仰卧起坐/长跑），则使用综合分
- 如果没有加分，综合分等于标准分

**降级到标准分（total_score）**：
- 如果综合分为空或未计算，则使用标准分
- 标准分 = Σ(单项得分 × 权重) / Σ权重

## 计算示例

### 示例1：六年级统计

假设六年级有144名学生，已测144人：

```
优秀（≥90分）：70人
良好（80-89分）：68人
及格（60-79分）：5人
不及格（<60分）：1人

优秀率 = 70 / 144 × 100% = 48.6%
良好率 = 68 / 144 × 100% = 47.2%
```

### 示例2：全校统计

假设全校有816名学生，已测816人：

```
优秀（≥90分）：599人
良好（80-89分）：161人
及格（60-79分）：51人
不及格（<60分）：5人

优秀率 = 599 / 816 × 100% = 73.4%
良好率 = 161 / 816 × 100% = 19.7%
```

## 前端显示

### 统计卡片组件

位置：`sports-web/src/components/PhysicalTest/StatisticsCards.jsx`

```jsx
<Card hoverable>
  <Statistic
    title="优秀率"
    value={summary.excellentRate || 0}
    prefix={<TrophyOutlined />}
    suffix="%"
    valueStyle={{ color: '#cf1322', fontSize: '24px' }}
  />
</Card>

<Card hoverable>
  <Statistic
    title="良好率"
    value={summary.goodRate || 0}
    prefix={<SmileOutlined />}
    suffix="%"
    valueStyle={{ color: '#1890ff', fontSize: '24px' }}
  />
</Card>
```

### 分班统计面板

位置：`sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx`

显示每个班级的：
- 总人数
- 已测人数
- 优秀率
- 良好率

## 数据来源

### API接口

**获取班级统计**：
```
GET /api/v2/sports/tests/statistics/class/{class_id}
```

**获取年级统计**：
```
GET /api/v2/sports/tests/statistics/grade/{grade}
```

**返回数据格式**：
```json
{
  "success": true,
  "data": {
    "tested": 144,
    "excellentRate": 48.6,
    "goodRate": 47.2,
    "gradeDistribution": {
      "优秀": 70,
      "良好": 68,
      "及格": 5,
      "不及格": 1
    }
  }
}
```

## 注意事项

### 1. 只统计已测学生
- 只计算 `test_date IS NOT NULL` 的记录
- 未测学生不参与统计

### 2. 分数优先级
- 优先使用 `composite_score`（综合分）
- 如果综合分为空，使用 `total_score`（标准分）
- 如果两者都为空，该记录不参与统计

### 3. 小数处理
- 比率保留一位小数
- 使用 `round()` 函数四舍五入

### 4. 边界情况
- 如果已测人数为0，优秀率和良好率都显示0%
- 分数刚好等于边界值（如90分）算入高等级（优秀）

## 验证方法

### 手动验证

```bash
# 查询数据库统计
python -c "
import sqlite3
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 统计各等级人数
cursor.execute('''
    SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN composite_score >= 90 THEN 1 ELSE 0 END) as excellent,
        SUM(CASE WHEN composite_score >= 80 AND composite_score < 90 THEN 1 ELSE 0 END) as good,
        SUM(CASE WHEN composite_score >= 60 AND composite_score < 80 THEN 1 ELSE 0 END) as pass,
        SUM(CASE WHEN composite_score < 60 THEN 1 ELSE 0 END) as fail
    FROM physical_tests
    WHERE test_date IS NOT NULL
''')

result = cursor.fetchone()
total, excellent, good, pass_count, fail = result

print(f'总人数: {total}')
print(f'优秀: {excellent} ({excellent/total*100:.1f}%)')
print(f'良好: {good} ({good/total*100:.1f}%)')
print(f'及格: {pass_count} ({pass_count/total*100:.1f}%)')
print(f'不及格: {fail} ({fail/total*100:.1f}%)')

conn.close()
"
```

### 当前系统数据

```
总人数: 816
优秀（≥90分）: 599人 (73.4%)
良好（80-89分）: 161人 (19.7%)
及格（60-79分）: 51人 (6.3%)
不及格（<60分）: 5人 (0.6%)
```

## 总结

优秀率和良好率的计算基于：
1. **综合分**（优先）或**标准分**
2. **已测学生**（有test_date的记录）
3. **等级标准**：优秀≥90分，良好80-89分
4. **计算公式**：(等级人数 / 已测总人数) × 100%

这符合国家学生体质健康标准的等级评定要求。

---

**文档日期**: 2026-01-16  
**系统版本**: v2.0  
**状态**: 已验证 ✅
