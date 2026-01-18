# 体测系统标准化 - 完整实施计划

## 🎯 目标

1. 统一前后端评分逻辑，消除数据不一致
2. 修复所有评分计算错误
3. 更新历史数据使统计正确
4. 建立可维护的代码架构

---

## 📋 问题总览

根据[全面审计报告](file:///C:/Users/jigu/.gemini/antigravity/brain/0de3959c-4b85-4bfd-a468-1391e4fedd8f/statistics_issue_report.md)，共发现 **10 个问题**：

| 类型 | 问题数 | 优先级 |
|------|--------|--------|
| 架构设计 | 2 | 🔴 P0 |
| 评分逻辑 | 4 | 🔴/🟡 P0-P1 |
| 数据一致性 | 2 | 🟡 P1 |
| 代码质量 | 2 | 🟢 P2 |

---

## Proposed Changes

### 阶段一：创建后端统一评分服务

#### [NEW] [services/score_calculation_service.py](file:///d:/github/20260114/sport-tools/sports-api/services/score_calculation_service.py)

创建统一评分服务，将前端 `scoringCalculator.js` 的正确逻辑移植到 Python：

```python
class ScoreCalculationService:
    """统一评分计算服务 - 单一数据源"""
    
    def __init__(self, db: Session):
        self.db = db
        self.standards = self._load_standards()
    
    def calculate_all_scores(self, test: PhysicalTest) -> ScoreResult:
        """计算所有分数 - 与前端逻辑完全一致"""
        pass
    
    def _parse_range_value(self, range_str: str) -> tuple:
        """解析范围格式 '13.5~18.1'"""
        pass
```

**关键功能**：
1. 正确解析评分表范围格式 `"13.5~18.1"`
2. 按年级和性别查询正确的 BMI 标准
3. 计算完整的附加分（包括初高中项目）
4. 统一字段映射

---

#### [MODIFY] [crud.py](file:///d:/github/20260114/sport-tools/sports-api/crud.py)

移除 `_calculate_full_scores()`，改用新服务：

```diff
- def _calculate_full_scores(self, test: PhysicalTest, db: Session):
-     # 800行旧代码...
+ def _calculate_scores(self, test: PhysicalTest, db: Session):
+     from services.score_calculation_service import ScoreCalculationService
+     return ScoreCalculationService(db).calculate_all_scores(test)
```

---

#### [MODIFY] [routes/v2/sports/tests.py](file:///d:/github/20260114/sport-tools/sports-api/routes/v2/sports/tests.py)

批量导入时使用新服务：

```diff
- scores = physical_test_crud._calculate_full_scores(existing_test, db)
+ from services.score_calculation_service import ScoreCalculationService
+ scores = ScoreCalculationService(db).calculate_all_scores(existing_test)
```

---

### 阶段二：重算历史数据

#### [NEW] [scripts/recalculate_scores.py](file:///d:/github/20260114/sport-tools/sports-api/scripts/recalculate_scores.py)

使用新评分服务重新计算所有 816 条记录：

```python
def recalculate_all():
    """重新计算所有体测记录的分数"""
    from services.score_calculation_service import ScoreCalculationService
    
    db = SessionLocal()
    service = ScoreCalculationService(db)
    
    tests = db.query(PhysicalTest).all()
    for test in tests:
        result = service.calculate_all_scores(test)
        test.total_score = result.standard_score
        test.bonus_score = result.bonus_score
        test.composite_score = result.total_score
        test.grade = result.grade
    
    db.commit()
```

---

### 阶段三：前端调整

#### [MODIFY] [SplitScoreManagement.jsx](file:///d:/github/20260114/sport-tools/sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx)

直接显示后端返回的分数，移除实时计算：

```diff
- const scoreResults = calculateAllScores(
-   selectedStudent.testItems || {},
-   selectedStudent.grade,
-   selectedStudent.gender,
-   standards
- )
+ // 直接使用后端返回的分数
+ const scoreResults = {
+   standardScore: selectedStudent.totalScore,
+   bonusScore: selectedStudent.bonusScore || 0,
+   totalScore: selectedStudent.compositeScore,
+   overallGrade: selectedStudent.gradeLevel
+ }
```

---

### 阶段四：统一字段命名

#### [NEW] [utils/field_mapping.py](file:///d:/github/20260114/sport-tools/sports-api/utils/field_mapping.py)

创建统一的字段映射常量：

```python
# 数据库字段 -> 前端字段
DB_TO_FRONTEND = {
    'vital_capacity': 'vitalCapacity',
    'run_50m': 'run50m',
    'sit_and_reach': 'sitAndReach',
    'skip_rope': 'ropeSkipping',
    # ...
}
```

---

## Verification Plan

### 阶段一验证

```bash
# 单元测试
cd sports-api
python -m pytest tests/test_score_calculation_service.py -v
```

### 阶段二验证

```bash
# 重算后验证优秀人数
python -c "
import sqlite3
conn = sqlite3.connect('sports_teaching.db')
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM physical_tests WHERE composite_score >= 90')
print('优秀人数:', cur.fetchone()[0])
"
```

**预期结果**: `优秀人数: 601`

### 阶段三验证

1. 访问学生成绩详情页
2. 确认显示的分数与数据库一致
3. 确认统计仪表板显示正确

---

## 实施步骤清单

| # | 任务 | 阶段 | 优先级 | 状态 |
|---|------|------|--------|------|
| 1 | 备份数据库 | 准备 | 🔴 P0 | [ ] |
| 2 | 创建 `ScoreCalculationService` | 一 | 🔴 P0 | [ ] |
| 3 | 实现评分表范围解析 | 一 | 🔴 P0 | [ ] |
| 4 | 实现 BMI 正确评分 | 一 | 🔴 P0 | [ ] |
| 5 | 实现完整附加分计算 | 一 | 🟡 P1 | [ ] |
| 6 | 修改 `crud.py` 使用新服务 | 一 | 🔴 P0 | [ ] |
| 7 | 修改 `tests.py` 导入逻辑 | 一 | 🔴 P0 | [ ] |
| 8 | 创建重算脚本并执行 | 二 | 🔴 P0 | [ ] |
| 9 | 验证优秀人数 = 601 | 二 | 🔴 P0 | [ ] |
| 10 | 修改前端直接显示后端分数 | 三 | 🟡 P1 | [ ] |
| 11 | 创建统一字段映射 | 四 | 🟢 P2 | [ ] |
| 12 | 端到端测试 | 验证 | 🟡 P1 | [ ] |

---

## User Review Required

> [!IMPORTANT]
> 请确认：
> 1. 是否同意将评分逻辑统一到后端？
> 2. 是否同意将前端改为只显示后端分数？
> 3. 预期优秀人数 601（73.65%）是否正确？
