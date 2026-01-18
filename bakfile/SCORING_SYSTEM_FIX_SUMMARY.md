# 评分系统修复总结

## 问题描述

原系统使用**线性插值法**计算成绩，但国家标准使用的是**阶梯式评分**。

### 错误示例
五年级男生肺活量2428ml：
- ❌ 旧算法：83.4分（在2450ml/85分和2110ml/60分之间线性插值）
- ✅ 新算法：80分（≥2200ml但<2450ml，取80分档位）

## 已完成工作

### 1. 导入完整评分标准 ✅
- 从CSV文件导入所有分数档位（100、95、90、85、80、78...10分）
- 新建`national_standard_items`表，包含完整评分表
- 共导入169条评分标准（各年级、性别、项目）

### 2. 重新计算所有成绩 ✅
- 使用阶梯式评分重新计算816条体测记录
- 更新`total_score`（标准分）、`bonus_score`（加分）、`composite_score`（综合分）

### 3. 验证结果 ✅
**王哈图（五年级男生）**：
- 身高：152.2cm，体重：55.5kg，BMI：24.0
- 肺活量：2428ml → 80分（旧：83.4分）
- 50米跑：11.6秒 → 50分（旧：54.2分）
- 坐位体前屈：14.2cm → 90分（旧：93.0分）
- 跳绳：131次 → 80分（旧：83.1分）
- BMI：24.0 → 100分
- **标准分：67.5分**（旧：82.7分）
- **综合分：67.5分**（旧：82.7分）

**全校统计**：
- 优秀(≥90分)：606人 (74.3%)
- 良好(80-90分)：148人 (18.1%)

## 待完成工作

### 1. 修改前端评分计算逻辑 ⚠️

**文件**：`sports-web/src/utils/scoringCalculator.js`

**需要修改的函数**：
1. `calculateScore()` - 删除线性插值逻辑
2. `calculateScoreFromCriteria()` - 改为阶梯式查表

**新逻辑**：
```javascript
function getScoreFromTable(value, scoringTable, isReverse = false) {
  // scoringTable格式: {100: 2900, 95: 2800, 90: 2700, ...}
  
  // 按分数排序
  const sortedScores = Object.keys(scoringTable)
    .map(Number)
    .sort((a, b) => b - a)
  
  if (isReverse) {
    // 反向评分（跑步）：成绩越小越好
    for (const score of sortedScores) {
      if (value <= scoringTable[score]) {
        return score
      }
    }
  } else {
    // 正向评分：成绩越大越好
    for (const score of sortedScores) {
      if (value >= scoringTable[score]) {
        return score
      }
    }
  }
  
  // 返回最低分
  return sortedScores[sortedScores.length - 1]
}
```

### 2. 修改后端API返回格式 ⚠️

**文件**：`sports-api/routes/national_standards.py`

**当前返回**：
```json
{
  "scoring_criteria": {
    "excellent": {"value": "2900"},
    "good": {"value": "2450"},
    "pass": {"value": "2110"}
  }
}
```

**需要改为**：
```json
{
  "scoring_table": {
    "100": "2900",
    "95": "2800",
    "90": "2700",
    "85": "2450",
    "80": "2200",
    ...
    "60": "2110",
    ...
    "10": "900"
  }
}
```

### 3. 更新前端服务层 ⚠️

**文件**：`sports-web/src/services/scoringService.js`

需要适配新的API返回格式。

### 4. 测试验证 ⚠️

1. 重启后端服务
2. 清除前端缓存
3. 验证几个学生的成绩计算是否正确
4. 验证统计数据是否准确

## 评分规则说明

### 阶梯式评分
- 每个项目有多个分数档位（100、95、90、85、80、78、76...10分）
- 每个档位对应一个成绩标准
- **不在两个档位之间插值，直接取对应档位的分数**

### 示例：五年级男生肺活量
| 分数 | 成绩标准 |
|------|----------|
| 100  | ≥2900ml  |
| 95   | ≥2800ml  |
| 90   | ≥2700ml  |
| 85   | ≥2450ml  |
| 80   | ≥2200ml  |
| 78   | ≥2110ml  |
| ...  | ...      |

**计算规则**：
- 2900ml → 100分
- 2800ml → 95分
- 2428ml → 80分（≥2200但<2450）
- 2200ml → 80分
- 2100ml → 78分（≥2110但<2200）

## 数据库变更

### 新表结构
```sql
CREATE TABLE national_standard_items (
    id INTEGER PRIMARY KEY,
    version_id INTEGER NOT NULL DEFAULT 1,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    scoring_table JSON NOT NULL,  -- 完整评分表
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)
```

### scoring_table格式
```json
{
  "100": "2900.0",
  "95": "2800.0",
  "90": "2700.0",
  "85": "2450.0",
  "80": "2200.0",
  "78": "2110.0",
  ...
}
```

## 注意事项

1. **前后端一致性**：前端和后端必须使用相同的评分逻辑
2. **缓存清理**：修改后需要清除前端评分标准缓存
3. **数据验证**：建议抽查几个学生的成绩，与国家标准表对照
4. **统计更新**：统计API已使用`composite_score`，无需修改

## 相关文件

### 后端
- `sports-api/sports_teaching.db` - 数据库（已更新）
- `import_full_scoring_standards.py` - 导入评分标准脚本
- `recalculate_all_scores.py` - 重新计算成绩脚本
- `sports-api/routes/national_standards.py` - 评分标准API（需修改）

### 前端
- `sports-web/src/utils/scoringCalculator.js` - 评分计算（需修改）
- `sports-web/src/services/scoringService.js` - 评分服务（需修改）
- `sports-web/src/utils/gradeStageMapping.js` - 年级映射（已修改，添加肺活量）

### 数据文件
- `国家学生体质健康标准/评分表/*.csv` - 完整评分表（已导入）

---

**创建时间**：2026-01-16
**状态**：后端已完成，前端待修改
