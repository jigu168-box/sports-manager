# 国家体质健康标准管理页面重构方案

## 一、重构目标

将现有的"测试项目配置"页面重构为"国家体质健康标准管理"页面，使其能够：
1. 完整展示后端已有的国家标准数据
2. 支持在线查看和编辑评分标准
3. 提供数据验证和管理功能
4. 作为评分系统的可视化管理界面

## 二、数据结构分析

### 后端数据结构（national_standard_items表）

```python
{
    "id": 1,
    "version_id": 2,
    "item_code": "bmi",
    "item_name": "体重指数(BMI)",
    "grade": "小学一年级",
    "gender": "男",
    "scoring_table": {
        "100": "13.5~18.1",
        "80": "≤13.4;18.2~20.3",
        "60": "≥20.4"
    },
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
}
```

### 评分表格式说明

**scoring_table 是一个JSON对象：**
- 键：分数（如"100", "95", "90"等）
- 值：条件字符串，支持多种格式：
  - 范围：`"13.5~18.1"` 表示 13.5 ≤ 值 ≤ 18.1
  - 小于等于：`"≤13.4"` 表示 值 ≤ 13.4
  - 大于等于：`"≥20.4"` 表示 值 ≥ 20.4
  - 多条件（分号分隔）：`"≤13.4;18.2~20.3"` 表示 (值 ≤ 13.4) 或 (18.2 ≤ 值 ≤ 20.3)
  - 精确值：`"1700.0"` 表示 值 ≥ 1700.0（用于肺活量等项目）

## 三、功能设计

### 3.1 主要功能模块

#### 模块1：标准查看
- **筛选器**
  - 版本选择（默认显示当前激活版本）
  - 年级选择（小学一年级~大学四年级）
  - 性别选择（男/女）
- **统计面板**
  - 总项目数
  - 当前筛选条件下的项目数
  - 按性别统计
- **项目列表**
  - 项目代码
  - 项目名称
  - 评分标准（展开显示所有分数档次）
  - 操作按钮（编辑、删除）

#### 模块2：标准编辑
- **编辑对话框**
  - 显示项目基本信息（只读）
  - 评分表编辑器（可视化编辑）
  - JSON预览（实时显示）
  - 数据验证（检查格式正确性）
- **批量编辑**
  - 选择多个项目
  - 批量调整分数
  - 批量导入

#### 模块3：版本管理
- 查看所有版本
- 切换激活版本
- 版本对比（可选）

#### 模块4：数据管理
- **导入功能**
  - 支持CSV格式
  - 支持JSON格式
  - 数据验证和预览
- **导出功能**
  - 导出当前筛选的数据
  - 导出全部数据
  - 支持CSV和JSON格式
- **数据验证**
  - 检查评分表完整性
  - 检查分数连续性
  - 检查条件合理性

## 四、页面布局

### 4.1 整体布局

```
┌─────────────────────────────────────────────────────────────┐
│  [← 返回]  国家学生体质健康标准管理                          │
├─────────────────────────────────────────────────────────────┤
│  筛选区域                                                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 版本: [2014版 ▼]  年级: [小学一年级 ▼]  性别: [男 ▼] │   │
│  │ [刷新] [导入] [导出] [数据验证]                       │   │
│  └─────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│  统计面板                                                     │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐             │
│  │总项目数│ │当前项目│ │男生项目│ │女生项目│             │
│  │  169   │ │   5    │ │   5    │ │   4    │             │
│  └────────┘ └────────┘ └────────┘ └────────┘             │
├─────────────────────────────────────────────────────────────┤
│  项目列表                                                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 项目代码 │ 项目名称 │ 评分标准 │ 更新时间 │ 操作     │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │ bmi     │ BMI     │ [展开▼]  │ 2024-01  │ [编辑]   │  │
│  │         │         │ 100分: 13.5~18.1                │  │
│  │         │         │  80分: ≤13.4;18.2~20.3          │  │
│  │         │         │  60分: ≥20.4                    │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │ vital_  │ 肺活量   │ [展开▼]  │ 2024-01  │ [编辑]   │  │
│  │ capacity│         │ 100分: 1700.0                   │  │
│  │         │         │  95分: 1600.0                   │  │
│  │         │         │  90分: 1500.0                   │  │
│  │         │         │  ...                            │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 编辑对话框

```
┌───────────────────────────────────────────────────┐
│  编辑评分标准                                      │
├───────────────────────────────────────────────────┤
│  项目信息                                          │
│  ┌─────────────────────────────────────────────┐ │
│  │ 项目代码: bmi                                │ │
│  │ 项目名称: 体重指数(BMI)                      │ │
│  │ 年级: 小学一年级    性别: 男                 │ │
│  │ 版本: 2014版                                 │ │
│  └─────────────────────────────────────────────┘ │
├───────────────────────────────────────────────────┤
│  评分标准编辑                                      │
│  ┌─────────────────────────────────────────────┐ │
│  │ 分数 │ 条件                    │ 操作      │ │
│  ├─────────────────────────────────────────────┤ │
│  │ 100  │ [13.5~18.1          ]  │ [删除]    │ │
│  │  80  │ [≤13.4;18.2~20.3    ]  │ [删除]    │ │
│  │  60  │ [≥20.4              ]  │ [删除]    │ │
│  └─────────────────────────────────────────────┘ │
│  [+ 添加分数档次]                                  │
├───────────────────────────────────────────────────┤
│  JSON预览（只读）                                  │
│  ┌─────────────────────────────────────────────┐ │
│  │ {                                           │ │
│  │   "100": "13.5~18.1",                      │ │
│  │   "80": "≤13.4;18.2~20.3",                │ │
│  │   "60": "≥20.4"                            │ │
│  │ }                                           │ │
│  └─────────────────────────────────────────────┘ │
├───────────────────────────────────────────────────┤
│  数据验证                                          │
│  ✅ 格式正确                                       │
│  ✅ 分数递减                                       │
│  ⚠️  建议：添加更多分数档次以提高精度              │
├───────────────────────────────────────────────────┤
│              [取消]  [保存并关闭]                  │
└───────────────────────────────────────────────────┘
```

## 五、技术实现

### 5.1 前端组件结构

```
NationalStandardsManagement/
├── index.jsx                    # 主组件
├── components/
│   ├── FilterBar.jsx           # 筛选栏
│   ├── StatisticsPanel.jsx     # 统计面板
│   ├── StandardsList.jsx       # 标准列表
│   ├── StandardItem.jsx        # 单个标准项
│   ├── EditStandardModal.jsx   # 编辑对话框
│   ├── ScoringTableEditor.jsx  # 评分表编辑器
│   ├── ImportModal.jsx         # 导入对话框
│   └── ExportModal.jsx         # 导出对话框
├── services/
│   └── nationalStandardsService.js  # API服务
└── utils/
    ├── scoringTableParser.js   # 评分表解析器
    └── dataValidator.js        # 数据验证器
```

### 5.2 API接口使用

**已有的后端API：**
```javascript
// 获取测试项目列表
GET /api/national-standards/items?grade=小学一年级&gender=男&version_id=2

// 获取单个项目
GET /api/national-standards/items/{item_id}

// 更新项目
PUT /api/national-standards/items/{item_id}

// 获取版本列表
GET /api/national-standards/versions

// 获取激活版本
GET /api/national-standards/versions/active

// 获取指定版本的项目
GET /api/national-standards/versions/{version_id}/items

// 获取统计信息
GET /api/national-standards/statistics?version_id=2
```

### 5.3 核心功能实现

#### 评分表解析器

```javascript
// utils/scoringTableParser.js

/**
 * 解析评分表条件字符串
 * @param {string} condition - 条件字符串，如 "13.5~18.1" 或 "≤13.4;18.2~20.3"
 * @returns {Array} 解析后的条件数组
 */
export const parseCondition = (condition) => {
  // 处理分号分隔的多条件
  const parts = condition.split(';').map(p => p.trim())
  
  return parts.map(part => {
    // 范围：13.5~18.1
    if (part.includes('~')) {
      const [min, max] = part.split('~').map(Number)
      return { type: 'range', min, max, display: `${min}~${max}` }
    }
    // 小于等于：≤13.4
    else if (part.startsWith('≤')) {
      const value = Number(part.substring(1))
      return { type: 'lte', value, display: `≤${value}` }
    }
    // 大于等于：≥20.4
    else if (part.startsWith('≥')) {
      const value = Number(part.substring(1))
      return { type: 'gte', value, display: `≥${value}` }
    }
    // 精确值或大于等于：1700.0
    else {
      const value = Number(part)
      return { type: 'gte', value, display: `≥${value}` }
    }
  })
}

/**
 * 格式化评分表为可读文本
 * @param {Object} scoringTable - 评分表对象
 * @returns {Array} 格式化后的数组
 */
export const formatScoringTable = (scoringTable) => {
  if (!scoringTable) return []
  
  return Object.entries(scoringTable)
    .map(([score, condition]) => ({
      score: Number(score),
      condition,
      parsed: parseCondition(condition)
    }))
    .sort((a, b) => b.score - a.score) // 按分数降序
}

/**
 * 验证评分表数据
 * @param {Object} scoringTable - 评分表对象
 * @returns {Object} 验证结果
 */
export const validateScoringTable = (scoringTable) => {
  const errors = []
  const warnings = []
  
  if (!scoringTable || Object.keys(scoringTable).length === 0) {
    errors.push('评分表不能为空')
    return { valid: false, errors, warnings }
  }
  
  const scores = Object.keys(scoringTable).map(Number).sort((a, b) => b - a)
  
  // 检查分数是否递减
  for (let i = 0; i < scores.length - 1; i++) {
    if (scores[i] <= scores[i + 1]) {
      errors.push(`分数应该递减: ${scores[i]} -> ${scores[i + 1]}`)
    }
  }
  
  // 检查是否有100分
  if (!scores.includes(100)) {
    warnings.push('建议包含100分档次')
  }
  
  // 检查是否有及格分（60分）
  if (!scores.includes(60)) {
    warnings.push('建议包含60分（及格）档次')
  }
  
  // 检查条件格式
  Object.entries(scoringTable).forEach(([score, condition]) => {
    try {
      parseCondition(condition)
    } catch (e) {
      errors.push(`分数${score}的条件格式错误: ${condition}`)
    }
  })
  
  return {
    valid: errors.length === 0,
    errors,
    warnings
  }
}
```

#### 评分表编辑器组件

```javascript
// components/ScoringTableEditor.jsx

import { useState, useEffect } from 'react'
import { Table, Input, Button, Space, message, Tag } from 'antd'
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons'

const ScoringTableEditor = ({ value, onChange }) => {
  const [entries, setEntries] = useState([])
  
  useEffect(() => {
    // 将对象转换为数组
    if (value) {
      const arr = Object.entries(value).map(([score, condition]) => ({
        score: Number(score),
        condition,
        key: score
      }))
      setEntries(arr.sort((a, b) => b.score - a.score))
    }
  }, [value])
  
  const handleAdd = () => {
    const newScore = entries.length > 0 ? Math.min(...entries.map(e => e.score)) - 5 : 100
    const newEntry = {
      score: newScore,
      condition: '',
      key: String(newScore)
    }
    const newEntries = [...entries, newEntry].sort((a, b) => b.score - a.score)
    setEntries(newEntries)
    updateValue(newEntries)
  }
  
  const handleDelete = (key) => {
    const newEntries = entries.filter(e => e.key !== key)
    setEntries(newEntries)
    updateValue(newEntries)
  }
  
  const handleScoreChange = (key, newScore) => {
    const newEntries = entries.map(e => 
      e.key === key ? { ...e, score: Number(newScore), key: String(newScore) } : e
    ).sort((a, b) => b.score - a.score)
    setEntries(newEntries)
    updateValue(newEntries)
  }
  
  const handleConditionChange = (key, newCondition) => {
    const newEntries = entries.map(e => 
      e.key === key ? { ...e, condition: newCondition } : e
    )
    setEntries(newEntries)
    updateValue(newEntries)
  }
  
  const updateValue = (newEntries) => {
    const obj = {}
    newEntries.forEach(e => {
      if (e.condition) {
        obj[String(e.score)] = e.condition
      }
    })
    onChange(obj)
  }
  
  const columns = [
    {
      title: '分数',
      dataIndex: 'score',
      width: 100,
      render: (score, record) => (
        <Input
          type="number"
          value={score}
          onChange={(e) => handleScoreChange(record.key, e.target.value)}
          style={{ width: 80 }}
        />
      )
    },
    {
      title: '条件',
      dataIndex: 'condition',
      render: (condition, record) => (
        <Input
          value={condition}
          onChange={(e) => handleConditionChange(record.key, e.target.value)}
          placeholder="如: 13.5~18.1 或 ≤13.4;18.2~20.3"
        />
      )
    },
    {
      title: '操作',
      width: 80,
      render: (_, record) => (
        <Button
          type="text"
          danger
          icon={<DeleteOutlined />}
          onClick={() => handleDelete(record.key)}
        />
      )
    }
  ]
  
  return (
    <div>
      <Table
        columns={columns}
        dataSource={entries}
        pagination={false}
        size="small"
      />
      <Button
        type="dashed"
        icon={<PlusOutlined />}
        onClick={handleAdd}
        style={{ width: '100%', marginTop: 8 }}
      >
        添加分数档次
      </Button>
    </div>
  )
}

export default ScoringTableEditor
```

## 六、实施步骤

### 第一阶段：基础功能（1-2天）
1. ✅ 创建主组件框架
2. ✅ 实现筛选功能（版本、年级、性别）
3. ✅ 实现列表展示（展开/收起评分标准）
4. ✅ 实现统计面板
5. ✅ 对接后端API

### 第二阶段：编辑功能（2-3天）
1. ✅ 创建编辑对话框
2. ✅ 实现评分表编辑器
3. ✅ 实现数据验证
4. ✅ 实现保存功能
5. ✅ 添加JSON预览

### 第三阶段：高级功能（2-3天）
1. ✅ 实现导入功能（CSV/JSON）
2. ✅ 实现导出功能
3. ✅ 实现批量编辑
4. ✅ 实现数据验证工具
5. ✅ 添加版本管理功能

### 第四阶段：优化和测试（1-2天）
1. ✅ UI/UX优化
2. ✅ 性能优化
3. ✅ 错误处理
4. ✅ 用户体验测试
5. ✅ 文档编写

## 七、优势分析

### 对比原方案的优势

**原方案（test_item_config表）：**
- ❌ 需要额外维护一个配置表
- ❌ 数据冗余（权重、单位等信息）
- ❌ 与评分系统脱节
- ❌ 维护成本高

**新方案（直接管理national_standard_items）：**
- ✅ 直接管理评分系统的核心数据
- ✅ 单一数据源，避免不一致
- ✅ 修改立即生效
- ✅ 维护成本低
- ✅ 可视化管理，易于发现和修复问题

### 实际应用场景

1. **发现评分标准错误**
   - 场景：发现某个年级的BMI标准有误
   - 操作：打开页面 → 筛选年级 → 找到BMI项 → 编辑 → 保存
   - 结果：立即生效，所有新的评分计算使用新标准

2. **批量调整标准**
   - 场景：需要根据新的国家标准更新所有项目
   - 操作：导出现有数据 → Excel编辑 → 导入更新
   - 结果：批量更新完成

3. **版本对比**
   - 场景：想知道2014版和2018版的差异
   - 操作：切换版本 → 对比查看
   - 结果：清晰了解标准变化

4. **数据验证**
   - 场景：担心数据有问题
   - 操作：点击"数据验证"按钮
   - 结果：自动检查所有标准的完整性和合理性

## 八、后续扩展

### 可选的高级功能

1. **标准对比工具**
   - 对比不同版本的差异
   - 对比不同年级的差异
   - 生成对比报告

2. **数据分析**
   - 分析学生成绩分布
   - 评估标准合理性
   - 生成统计图表

3. **历史记录**
   - 记录所有修改历史
   - 支持回滚
   - 审计日志

4. **权限管理**
   - 只有管理员可以编辑
   - 普通用户只能查看
   - 操作日志记录

## 九、总结

这个重构方案的核心思想是：
1. **简化架构** - 去掉冗余的配置表，直接管理核心数据
2. **提升可维护性** - 可视化管理，易于发现和修复问题
3. **增强实用性** - 提供实际需要的功能（编辑、导入、导出、验证）
4. **保证一致性** - 单一数据源，避免数据不一致

这个方案充分利用了后端已有的完善评分系统，将其转化为一个强大的可视化管理工具。
