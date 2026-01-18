# 评分和加分系统完整指南

## 文档版本
- **创建日期**：2026-01-15
- **最后更新**：2026-01-15
- **标准依据**：《国家学生体质健康标准》2014年修订版

---

## 目录
1. [系统概述](#系统概述)
2. [评分系统](#评分系统)
3. [加分系统](#加分系统)
4. [数据库结构](#数据库结构)
5. [前端实现](#前端实现)
6. [后端实现](#后端实现)
7. [常见问题](#常见问题)
8. [测试验证](#测试验证)

---

## 系统概述

### 总分构成
```
学年总分 = 标准分 + 附加分
- 标准分：满分 100 分
- 附加分：满分 20 分
- 学年总分：最高 120 分（不封顶在100分）
```

### 核心原则
1. **标准分**：各单项得分的加权平均
2. **附加分**：单项得分超过 100 分后，根据额外成绩查表获得
3. **前提条件**：只有单项得分 ≥ 100 分才能获得加分

---

## 评分系统

### 1. 评分流程

```
原始成绩 → 单项得分(0-100+) → 标准分(0-100) → 综合分(0-120)
                ↓
            加分计算(0-20)
```

### 2. 单项评分标准

每个项目有三个档位：
- **优秀**：100 分
- **良好**：85 分
- **及格**：60 分

**特殊项目 - BMI（体重指数）**：
- 计算公式：BMI = 体重(kg) / 身高(m)²
- 精度要求：身高和体重保留一位小数，BMI结果保留一位小数
- 显示位置：在成绩明细表中，位于所有测试项目之后、标准分之前
- 单位：kg/m²

**评分方式**：
- 正向项目（跳绳、引体向上、仰卧起坐、立定跳远等）：成绩越大越好
- 反向项目（跑步）：成绩越小越好

**计算公式**（线性插值）：
```javascript
// 正向项目
if (成绩 >= 优秀标准) return 100
if (成绩 >= 良好标准) return 85 + (成绩 - 良好) / (优秀 - 良好) * 15
if (成绩 >= 及格标准) return 60 + (成绩 - 及格) / (良好 - 及格) * 25
return Math.max(0, 60 - (及格 - 成绩) / 及格 * 20)

// 反向项目（跑步）
if (成绩 <= 优秀标准) return 100
if (成绩 <= 良好标准) return 85 + (优秀 - 成绩) / (优秀 - 良好) * 15
if (成绩 <= 及格标准) return 60 + (良好 - 成绩) / (良好 - 及格) * 25
return Math.max(0, 60 - (成绩 - 及格) / 及格 * 20)
```

### 3. 标准分计算

```javascript
标准分 = Σ(单项得分) / 项目数量
```

**注意事项**：
- 只计算有成绩的项目
- BMI 作为一个独立项目计算
- 结果保留一位小数

---

## 加分系统

### 1. 加分项目

#### 小学（一至六年级）
| 性别 | 加分项目 | 单项上限 |
|------|----------|----------|
| 男女 | 一分钟跳绳 | 20 分 |

#### 初中、高中、大学
| 性别 | 加分项目 | 单项上限 |
|------|----------|----------|
| 男 | 引体向上 | 10 分 |
| 男 | 1000米跑 | 10 分 |
| 女 | 一分钟仰卧起坐 | 10 分 |
| 女 | 800米跑 | 10 分 |

**总加分上限**：20 分

### 2. 加分计算流程

```
1. 检查单项得分是否 ≥ 100 分
   ↓ 是
2. 从评分标准获取满分成绩（excellent）
   ↓
3. 计算额外成绩
   - 正向项目：实际成绩 - 满分成绩
   - 反向项目：满分成绩 - 实际成绩
   ↓
4. 根据额外成绩查加分表
   ↓
5. 累加各项加分（不超过 20 分）
```

### 3. 加分指标评分表

#### 表 2-1/2-2：小学男生/女生一分钟跳绳
| 加分 | 满分后额外次数 |
|------|----------------|
| 20   | 40             |
| 19   | 38             |
| 18   | 36             |
| 17   | 34             |
| 16   | 32             |
| 15   | 30             |
| 14   | 28             |
| 13   | 26             |
| 12   | 24             |
| 11   | 22             |
| 10   | 20             |
| 9    | 18             |
| 8    | 16             |
| 7    | 14             |
| 6    | 12             |
| 5    | 10             |
| 4    | 8              |
| 3    | 6              |
| 2    | 4              |
| 1    | 2              |

#### 表 2-3：男生引体向上
| 加分 | 满分后额外次数 |
|------|----------------|
| 10   | 10             |
| 9    | 9              |
| 8    | 8              |
| 7    | 7              |
| 6    | 6              |
| 5    | 5              |
| 4    | 4              |
| 3    | 3              |
| 2    | 2              |
| 1    | 1              |

#### 表 2-4：女生一分钟仰卧起坐
| 加分 | 满分后额外次数 |
|------|----------------|
| 10   | 13             |
| 9    | 12             |
| 8    | 11             |
| 7    | 10             |
| 6    | 9              |
| 5    | 8              |
| 4    | 7              |
| 3    | 6              |
| 2    | 4              |
| 1    | 2              |

#### 表 2-5：男生 1000 米跑
| 加分 | 满分后快的秒数 |
|------|----------------|
| 10   | 35             |
| 9    | 32             |
| 8    | 29             |
| 7    | 26             |
| 6    | 23             |
| 5    | 20             |
| 4    | 16             |
| 3    | 12             |
| 2    | 8              |
| 1    | 4              |

#### 表 2-6：女生 800 米跑
| 加分 | 满分后快的秒数 |
|------|----------------|
| 10   | 50             |
| 9    | 45             |
| 8    | 40             |
| 7    | 35             |
| 6    | 30             |
| 5    | 25             |
| 4    | 20             |
| 3    | 15             |
| 2    | 10             |
| 1    | 5              |

### 4. 加分计算示例

#### 示例 1：二年级女生跳绳
- **满分标准**：127 次
- **实际成绩**：132 次
- **单项得分**：100 分
- **额外次数**：132 - 127 = 5 次
- **查表结果**：5 次 → 2 分（5 ≥ 4，< 6）
- **最终加分**：2 分 ✓

#### 示例 2：三年级女生跳绳
- **满分标准**：139 次
- **实际成绩**：193 次
- **单项得分**：100 分
- **额外次数**：193 - 139 = 54 次
- **查表结果**：54 次 → 20 分（54 ≥ 40）
- **最终加分**：20 分（达到上限）✓

#### 示例 3：初中男生双项
- **引体向上**：满分 10 次，实际 18 次 → 额外 8 次 → 8 分
- **1000米跑**：满分 210 秒，实际 180 秒 → 快 30 秒 → 7 分
- **总加分**：8 + 7 = 15 分 ✓

---

## 数据库结构

### 1. 评分标准表（national_standard_items）

```sql
CREATE TABLE national_standard_items (
    id INTEGER PRIMARY KEY,
    version_id INTEGER NOT NULL,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,        -- 格式：小学三年级、初中一年级
    gender VARCHAR(10) NOT NULL,       -- 男/女
    scoring_criteria JSON,             -- 评分标准
    ...
)
```

### 2. scoring_criteria 数据格式

```json
{
  "excellent": {
    "value": "139.0"
  },
  "good": {
    "value": "117.0"
  },
  "pass": {
    "value": "102.0"
  }
}
```

**注意**：
- `value` 是字符串类型，需要 `parseFloat()` 转换
- 不同项目可能使用不同的字段名（`min_count`、`max_time`、`min_distance` 等）
- 代码中使用兼容性提取：`criteria.excellent?.min_count || criteria.excellent?.value || criteria.excellent`

### 3. 年级格式

**数据库格式**：
- 小学：`小学一年级`、`小学二年级`、...、`小学六年级`
- 初中：`初中一年级`、`初中二年级`、`初中三年级`
- 高中：`高中一年级`、`高中二年级`、`高中三年级`
- 大学：`大学一年级`、`大学二年级`、`大学三年级`、`大学四年级`

**前端格式**：
- 小学：`一年级`、`二年级`、...、`六年级`
- 初中：`初一`、`初二`、`初三`
- 高中：`高一`、`高二`、`高三`

**转换逻辑**（在 API 调用前）：
```javascript
const primaryGrades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
const middleGrades = ['初一', '初二', '初三']
const highGrades = ['高一', '高二', '高三']

if (primaryGrades.includes(grade)) {
  fullGrade = `小学${grade}`
} else if (middleGrades.includes(grade)) {
  fullGrade = `初中${grade}`
} else if (highGrades.includes(grade)) {
  fullGrade = `高中${grade}`
}
```

---

## 前端实现

### 1. 核心文件

```
sports-web/src/
├── utils/
│   └── scoringCalculator.js          # 评分和加分计算逻辑
├── services/
│   └── scoringService.js             # 评分标准 API 调用
└── components/
    └── PhysicalTest/
        └── SplitScoreManagement.jsx  # 成绩管理界面
```

### 2. 关键函数

#### scoringCalculator.js

```javascript
// 计算单项得分
export function calculateItemScore(itemCode, value, grade, gender, testItems, scoringStandards)

// 计算标准分
export function calculateStandardScore(testItems, grade, gender, scoringStandards)

// 计算加分
export function calculateBonusScore(testItems, grade, gender, itemScores, scoringStandards)

// 计算所有成绩
export function calculateAllScores(testItems, grade, gender, scoringStandards)
```

#### scoringService.js

```javascript
// 获取评分标准（带年级格式转换）
export const getScoringStandards = async (grade, gender)
```

### 3. 加分表数据

```javascript
const BONUS_SCORE_TABLES = {
  primary_male_ropeSkipping: { 20: 40, 19: 38, ..., 1: 2 },
  primary_female_ropeSkipping: { 20: 40, 19: 38, ..., 1: 2 },
  male_pullUps: { 10: 10, 9: 9, ..., 1: 1 },
  female_sitUps: { 10: 13, 9: 12, ..., 1: 2 },
  male_run1000m: { 10: 35, 9: 32, ..., 1: 4 },
  female_run800m: { 10: 50, 9: 45, ..., 1: 5 }
}
```

### 4. UI 显示规则

```javascript
// 加分显示
{scoreResults.bonusScore > 0 
  ? `+${scoreResults.bonusScore}` 
  : (scoreResults.bonusScore === 0 ? '0' : '--')
}

// 满分标签（只有达到 20 分才显示）
{scoreResults.bonusScore >= 20 && (
  <Text>(满分)</Text>
)}

// BMI显示（保留一位小数）
const bmiValue = parseFloat((weight / Math.pow(height / 100, 2)).toFixed(1))

// 成绩明细表显示顺序
1. 所有测试项目（身高、体重、肺活量、跑步等）
2. BMI（计算项目，紫色显示）
注：标准分、加分、综合分显示在表格上方的汇总区域
```

---

## 后端实现

### 1. 核心文件

```
sports-api/
├── routes/
│   └── national_standards.py         # 评分标准 API
├── models_national_standards.py      # 数据模型
└── database.py                       # 数据库配置
```

### 2. API 端点

```
GET /api/national-standards/items
参数：
  - grade: 年级（小学三年级）
  - gender: 性别（男/女）
  - version_id: 版本ID（可选，默认使用默认版本）

返回：
{
  "success": true,
  "data": {
    "items": [...],
    "total": 6,
    "version_id": 2
  }
}
```

### 3. 数据库位置

**重要**：后端使用的数据库文件是 `sports-api/sports_teaching.db`，不是根目录的！

---

## 常见问题

### 1. 加分显示为 "--"

**原因**：`bonusScore` 为 `0` 时，`0 || '--'` 返回 `'--'`

**解决**：
```javascript
{scoreResults.bonusScore > 0 
  ? `+${scoreResults.bonusScore}` 
  : (scoreResults.bonusScore === 0 ? '0' : '--')
}
```

### 2. 加分计算为 0

**可能原因**：
1. 单项得分未达到 100 分
2. 评分标准数据为空
3. 年级格式不匹配
4. 满分成绩提取失败

**排查步骤**：
```javascript
// 1. 检查单项得分
console.log('单项得分:', itemScores)

// 2. 检查评分标准
console.log('评分标准:', scoringStandards)

// 3. 检查满分成绩提取
const excellentValue = parseFloat(
  criteria.excellent?.min_count || 
  criteria.excellent?.value || 
  criteria.excellent
)
console.log('满分成绩:', excellentValue)

// 4. 检查额外成绩
const extraValue = actualValue - excellentValue
console.log('额外成绩:', extraValue)
```

### 3. 评分标准为空

**原因**：
1. 数据库表未创建
2. 年级格式不匹配（前端传"三年级"，数据库存"小学三年级"）
3. 数据库文件位置错误

**解决**：
1. 运行 `python sports-api/database.py` 创建表
2. 在 API 调用前转换年级格式
3. 确认使用 `sports-api/sports_teaching.db`

### 4. 满分标签显示错误

**原因**：只要有加分就显示"满分项"

**解决**：只有加分 ≥ 20 分才显示
```javascript
{scoreResults.bonusScore >= 20 && (
  <Text>(满分)</Text>
)}
```

---

## 测试验证

### 1. 单元测试

#### 测试加分计算

```javascript
// 测试用例 1：小学跳绳满分后多跳 5 次
const testItems = { ropeSkipping: 132 }
const itemScores = { ropeSkipping: { score: 100 } }
const scoringStandards = { 
  skip_rope: { 
    scoringCriteria: { excellent: { value: '127.0' } } 
  } 
}
const result = calculateBonusScore(testItems, '二年级', 'female', itemScores, scoringStandards)
// 期望：2 分（132 - 127 = 5 次 → 2 分）

// 测试用例 2：小学跳绳满分后多跳 54 次
const testItems2 = { ropeSkipping: 193 }
const itemScores2 = { ropeSkipping: { score: 100 } }
const scoringStandards2 = { 
  skip_rope: { 
    scoringCriteria: { excellent: { value: '139.0' } } 
  } 
}
const result2 = calculateBonusScore(testItems2, '三年级', 'female', itemScores2, scoringStandards2)
// 期望：20 分（193 - 139 = 54 次 → 20 分）
```

### 2. 数据库验证

```bash
# 检查评分标准
python check_grade_standard.py 小学三年级 女 skip_rope

# 检查数据库内容
python check_standards.py
```

### 3. API 测试

```bash
# 测试评分标准 API
curl "http://localhost:8000/api/national-standards/items?grade=小学三年级&gender=女"
```

---

## 维护清单

### 定期检查
- [ ] 数据库文件位置正确（`sports-api/sports_teaching.db`）
- [ ] 评分标准数据完整（212 条记录）
- [ ] 年级格式转换正常
- [ ] 加分表数据准确

### 更新标准时
1. 更新数据库中的 `scoring_criteria`
2. 如果加分规则变化，更新 `BONUS_SCORE_TABLES`
3. 运行测试验证
4. 更新文档

### 添加新年级时
1. 在数据库中添加对应年级的评分标准
2. 在前端年级转换逻辑中添加映射
3. 测试新年级的评分和加分

---

## 相关文档

- `BONUS_SCORE_TABLES_IMPLEMENTATION.md` - 加分表实现详解
- `BONUS_SCORE_CORRECT_LOGIC.md` - 加分正确逻辑说明
- `BONUS_SCORE_FINAL_UPDATE.md` - 最终更新总结
- `SCORING_SYSTEM_FINAL.md` - 评分系统说明

---

## 技术支持

如遇问题，请检查：
1. 浏览器控制台日志（特别是"加分计算开始"到"加分计算结束"部分）
2. 数据库中的评分标准数据
3. 年级格式是否正确转换
4. 单项得分是否达到 100 分

**调试模式**：代码中已添加详细的 `console.log`，可以追踪整个计算过程。

---

**最后更新**：2026-01-15
**维护者**：开发团队
**版本**：1.0.0
