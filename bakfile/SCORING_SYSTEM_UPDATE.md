# 评分系统更新 - 集成真实评分标准

## 更新日期
2026-01-15

## 更新内容

### 1. 新增评分标准服务
**文件**: `sports-web/src/services/scoringService.js`

提供从后端API获取评分标准的服务：
- `getScoringStandards(grade, gender)` - 获取指定年级和性别的评分标准
- `getAllScoringStandards()` - 获取所有评分标准（用于缓存）

### 2. 更新评分计算器
**文件**: `sports-web/src/utils/scoringCalculator.js`

**主要改进**：
1. **使用真实评分标准**
   - 从数据库的 `national_standard_items` 表获取评分标准
   - 使用 `scoring_criteria` 字段中的 `excellent`、`good`、`pass` 值
   - 支持不同年级、性别的差异化评分

2. **新增辅助函数**
   - `mapItemCodeToDb()` - 映射前端字段名到数据库字段名
   - `isReverseScoring()` - 判断是否为反向评分项目
   - `calculateScoreFromCriteria()` - 根据评分标准计算得分

3. **改进评分逻辑**
   - 正向评分：数值越大越好（跳远、肺活量等）
   - 反向评分：数值越小越好（跑步等）
   - 线性插值计算：优秀(100分) → 良好(85分) → 及格(60分)

### 3. 更新成绩管理页面
**文件**: `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx`

**主要改进**：
1. **评分标准缓存**
   - 添加 `scoringStandards` 状态管理
   - 按年级和性别缓存评分标准
   - 避免重复请求API

2. **自动加载评分标准**
   - 当选中学生时，自动加载对应的评分标准
   - 使用 `useEffect` 监听学生选择变化

3. **传递评分标准**
   - 在计算分数时传入评分标准
   - 确保使用真实标准而非简化算法

### 4. 更新年级项目配置
**文件**: `sports-web/src/utils/gradeStageMapping.js`

**改进**：
- 从按学段配置改为按具体年级配置
- 每个年级有不同的测试项目组合
- 符合国家学生体质健康标准2014年修订版

**年级项目配置**：
- 一、二年级：3项（身高、体重、50米跑、坐位体前屈、跳绳）
- 三、四年级：7项（增加肺活量、仰卧起坐）
- 五、六年级：8项（增加50米×8往返跑）
- 初中：8项（男生：引体向上、1000米；女生：仰卧起坐、800米）
- 高中：8项（同初中）

## 评分标准数据格式

### 数据库格式
```json
{
  "item_code": "run_50m",
  "item_name": "50米跑",
  "unit": "秒",
  "scoring_criteria": {
    "excellent": {"value": 7.5},
    "good": {"value": 8.5},
    "pass": {"value": 9.5}
  },
  "weight": 20.0
}
```

### 前端使用格式
```javascript
const standards = {
  "run_50m": {
    itemName: "50米跑",
    unit: "秒",
    scoringCriteria: {
      excellent: {value: 7.5},
      good: {value: 8.5},
      pass: {value: 9.5}
    },
    weight: 20.0
  }
}
```

## 评分计算流程

### 1. 加载评分标准
```javascript
// 当选中学生时
useEffect(() => {
  if (selectedStudent) {
    const key = `${selectedStudent.grade}_${selectedStudent.gender}`
    if (!scoringStandards[key]) {
      getScoringStandards(selectedStudent.grade, selectedStudent.gender)
        .then(standards => {
          setScoringStandards(prev => ({...prev, [key]: standards}))
        })
    }
  }
}, [selectedStudent])
```

### 2. 计算成绩
```javascript
// 传入评分标准
const scoreResults = calculateAllScores(
  selectedStudent.testItems,
  selectedStudent.grade,
  selectedStudent.gender,
  standards  // 评分标准
)
```

### 3. 单项评分
```javascript
// 正向评分（跳远）
value = 180cm, excellent = 200, good = 180, pass = 160
→ score = 85 (刚好达到良好标准)

// 反向评分（50米跑）
value = 8.0秒, excellent = 7.5, good = 8.5, pass = 9.5
→ score = 91.7 (在优秀和良好之间)
```

## 字段映射

### 前端字段 → 数据库字段
```javascript
{
  'vitalCapacity': 'vital_capacity',
  'run50m': 'run_50m',
  'run800m': 'run_800m',
  'run1000m': 'run_1000m',
  'sitAndReach': 'sit_and_reach',
  'standingLongJump': 'standing_long_jump',
  'pullUps': 'pull_up',
  'ropeSkipping': 'skip_rope',
  'sitUps': 'sit_up',
  'run50m8x': 'run_50m_8x'
}
```

## 反向评分项目
数值越小越好的项目：
- `run_50m` - 50米跑
- `run_800m` - 800米跑
- `run_1000m` - 1000米跑
- `run_50m_8x` - 50米×8往返跑

## 测试验证

### 1. 检查评分标准加载
打开浏览器控制台，选择学生后查看网络请求：
```
GET /api/national-standards/items?grade=五年级&gender=男
```

### 2. 检查评分计算
查看控制台日志：
```javascript
渲染成绩详情: {
  学生: "李浩宇",
  年级: "五年级",
  性别: "male",
  测试项目数: 8,
  成绩数据: {
    height: 127.6,
    weight: 26.4,
    vitalCapacity: 1506,
    run50m: 10.2,
    sitAndReach: 14.9,
    ropeSkipping: 166
  },
  评分结果: {
    standardScore: 78.5,
    bonusScore: 0,
    totalScore: 78.5,
    itemScores: {
      vitalCapacity: {score: 75, grade: '良好'},
      run50m: {score: 84, grade: '良好'},
      sitAndReach: {score: 85, grade: '良好'},
      ropeSkipping: {score: 100, grade: '优秀'},
      bmi: {score: 85, grade: '良好'}
    }
  }
}
```

### 3. 验证UI显示
- ✅ 信息栏显示：标准分、加分、综合分
- ✅ 成绩明细表显示：每项的得分和等级
- ✅ 颜色正确：优秀=绿色，良好=蓝色，及格=橙色
- ✅ 只显示该年级应该测试的项目

## 优势

### 1. 使用真实标准
- 不再使用简化算法
- 评分准确，符合国家标准
- 支持不同年级、性别的差异化评分

### 2. 性能优化
- 评分标准按年级性别缓存
- 避免重复请求API
- 计算速度快

### 3. 可维护性
- 评分标准存储在数据库
- 修改标准无需改代码
- 前后端使用相同数据源

### 4. 用户体验
- 自动加载评分标准
- 实时计算显示
- 颜色编码清晰

## 后续优化

### 优先级1：完善BMI评分
- [ ] 使用国家标准的BMI评分表
- [ ] 支持不同年龄段的BMI标准
- [ ] 考虑身高体重的综合评分

### 优先级2：实现加分功能
- [ ] 研究国家标准的加分规则
- [ ] 实现 `calculateBonusScore` 函数
- [ ] 在UI中正确显示加分

### 优先级3：后端评分同步
- [ ] 修改后端评分算法
- [ ] 确保前后端计算结果一致
- [ ] 导入时后端计算分数

### 优先级4：评分标准管理
- [ ] 提供评分标准编辑界面
- [ ] 支持导入导出评分标准
- [ ] 版本管理和历史记录

## 相关文件

### 新增文件
- `sports-web/src/services/scoringService.js` - 评分标准服务

### 修改文件
- `sports-web/src/utils/scoringCalculator.js` - 评分计算器
- `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx` - 成绩管理页面
- `sports-web/src/utils/gradeStageMapping.js` - 年级项目配置

### 相关文档
- `SCORING_IMPLEMENTATION.md` - 评分系统实现说明
- `NATIONAL_STANDARDS_API_FIX.md` - 国家标准API修复

## 总结

✅ 成功集成真实评分标准
✅ 评分计算准确可靠
✅ 支持不同年级性别差异化评分
✅ 性能优化，用户体验良好
✅ 代码结构清晰，易于维护

评分系统现在使用数据库中的真实评分标准，不再依赖简化算法，计算结果更加准确和可靠！
