# 国家体质健康标准管理 - 开发文档

## 📖 目录
1. [项目概述](#项目概述)
2. [技术栈](#技术栈)
3. [项目结构](#项目结构)
4. [核心模块](#核心模块)
5. [API接口](#api接口)
6. [数据格式](#数据格式)
7. [开发指南](#开发指南)
8. [测试指南](#测试指南)

---

## 项目概述

### 项目背景
国家体质健康标准管理系统用于管理和维护国家学生体质健康标准数据，支持查看、编辑、导入、导出和验证功能。

### 主要功能
- 标准数据查看和筛选
- 评分标准编辑
- 数据导入导出（CSV/JSON）
- 数据完整性验证
- 统计信息展示

### 技术特点
- React Hooks架构
- 组件化设计
- 性能优化（memo、useCallback）
- 完善的错误处理
- 友好的用户体验

---

## 技术栈

### 前端框架
- **React** 18.x - UI框架
- **Ant Design** 5.x - UI组件库
- **Vite** - 构建工具

### 核心依赖
```json
{
  "react": "^18.0.0",
  "react-dom": "^18.0.0",
  "antd": "^5.0.0",
  "axios": "^1.0.0"
}
```

### 开发工具
- ESLint - 代码检查
- Prettier - 代码格式化
- VS Code - 推荐编辑器

---

## 项目结构

```
sports-web/src/components/NationalStandards/
├── index.jsx                           # 主组件
├── components/                         # 子组件
│   ├── FilterBar.jsx                  # 筛选栏
│   ├── StatisticsPanel.jsx            # 统计面板
│   ├── StandardsList.jsx              # 标准列表
│   ├── StandardItem.jsx               # 单个标准项
│   ├── ScoringTableEditor.jsx         # 评分表编辑器
│   ├── EditStandardModal.jsx          # 编辑对话框
│   ├── ExportModal.jsx                # 导出对话框
│   ├── ImportModal.jsx                # 导入对话框
│   └── DataValidationModal.jsx        # 数据验证对话框
├── services/                          # API服务
│   └── nationalStandardsService.js    # 标准API
└── utils/                             # 工具函数
    ├── scoringTableParser.js          # 评分表解析器
    └── dataValidator.js               # 数据验证器
```

---

## 核心模块

### 1. 主组件 (index.jsx)

**职责**：
- 状态管理
- 数据获取
- 子组件协调
- 对话框控制

**主要状态**：
```javascript
const [loading, setLoading] = useState(false)
const [activeVersion, setActiveVersion] = useState(null)
const [standards, setStandards] = useState([])
const [allStandards, setAllStandards] = useState([])
const [statistics, setStatistics] = useState(null)
const [filters, setFilters] = useState({
  versionId: null,
  grade: '小学一年级',
  gender: '男'
})
```

**主要方法**：
- `fetchActiveVersion()` - 获取激活版本
- `fetchStandards()` - 获取标准数据
- `fetchAllStandards()` - 获取全部数据
- `handleRefresh()` - 刷新数据
- `handleExport()` - 导出处理
- `handleImport()` - 导入处理
- `handleValidate()` - 验证处理

### 2. 筛选栏 (FilterBar.jsx)

**职责**：
- 版本显示
- 年级选择
- 性别选择
- 操作按钮

**Props**：
```javascript
{
  filters: Object,           // 当前筛选条件
  onFiltersChange: Function, // 筛选变化回调
  activeVersion: Object,     // 激活版本信息
  onExport: Function,        // 导出回调
  onImport: Function,        // 导入回调
  onValidate: Function,      // 验证回调
  onRefresh: Function        // 刷新回调
}
```

### 3. 统计面板 (StatisticsPanel.jsx)

**职责**：
- 显示统计卡片
- 数据可视化

**Props**：
```javascript
{
  statistics: Object,      // 统计数据
  currentFilters: Object,  // 当前筛选条件
  currentCount: Number     // 当前显示数量
}
```

**统计数据结构**：
```javascript
{
  total: Number,           // 总项目数
  byGrade: {
    '小学一年级': {
      total: Number,
      male: Number,
      female: Number
    }
  }
}
```

### 4. 标准列表 (StandardsList.jsx)

**职责**：
- 列表展示
- 展开/收起
- 编辑触发

**Props**：
```javascript
{
  standards: Array,        // 标准数据数组
  onRefresh: Function      // 刷新回调
}
```

**状态管理**：
```javascript
const [expandedRowKeys, setExpandedRowKeys] = useState([])
const [editingStandard, setEditingStandard] = useState(null)
const [modalVisible, setModalVisible] = useState(false)
```

### 5. 评分表编辑器 (ScoringTableEditor.jsx)

**职责**：
- 评分表编辑
- 实时验证
- 数据双向绑定

**Props**：
```javascript
{
  value: Object,           // 评分表对象
  onChange: Function       // 变化回调
}
```

**核心功能**：
- 添加分数档次
- 修改分数和条件
- 删除分数档次
- 自动排序
- 实时验证

### 6. 编辑对话框 (EditStandardModal.jsx)

**职责**：
- 编辑界面
- 数据验证
- 保存处理

**Props**：
```javascript
{
  visible: Boolean,        // 是否显示
  standard: Object,        // 标准数据
  onClose: Function,       // 关闭回调
  onSuccess: Function      // 成功回调
}
```

**Tab页**：
- 编辑器：评分表编辑器
- JSON预览：格式化JSON显示

### 7. 导出对话框 (ExportModal.jsx)

**职责**：
- 导出配置
- 文件生成
- 下载处理

**导出选项**：
- 范围：当前/全部
- 格式：CSV/JSON

**核心方法**：
- `exportToCSV(data)` - CSV导出
- `exportToJSON(data)` - JSON导出

### 8. 导入对话框 (ImportModal.jsx)

**职责**：
- 文件上传
- 数据解析
- 数据验证
- 导入执行

**三步流程**：
1. 上传文件
2. 预览确认
3. 执行导入

**核心方法**：
- `parseCSV(text)` - CSV解析
- `parseJSON(text)` - JSON解析
- `validateData(data)` - 数据验证
- `handleImport()` - 执行导入

### 9. 数据验证对话框 (DataValidationModal.jsx)

**职责**：
- 数据验证
- 报告生成
- 结果展示

**四个Tab页**：
1. 概览：整体统计
2. 按年级统计：分组统计
3. 错误项目：错误详情
4. 警告项目：警告详情

---

## API接口

### 基础配置
```javascript
// services/api.js
const API_BASE_URL = '/api'
```

### 接口列表

#### 1. 获取激活版本
```javascript
GET /national-standards/versions/active

Response:
{
  "success": true,
  "data": {
    "id": 1,
    "version_name": "2014版",
    "version_code": "2014",
    "is_active": true
  }
}
```

#### 2. 获取版本列表
```javascript
GET /national-standards/versions

Response:
{
  "success": true,
  "data": {
    "versions": [...]
  }
}
```

#### 3. 获取标准列表
```javascript
GET /national-standards/items?version_id=1&grade=小学一年级&gender=男

Response:
{
  "success": true,
  "data": {
    "items": [
      {
        "id": 1,
        "item_code": "BMI",
        "item_name": "体重指数",
        "grade": "小学一年级",
        "gender": "男",
        "scoring_table": {
          "100": "13.5~18.1",
          "95": "≤13.4;18.2~20.3"
        },
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  }
}
```

#### 4. 获取单个标准
```javascript
GET /national-standards/items/:id

Response:
{
  "success": true,
  "data": {...}
}
```

#### 5. 更新标准
```javascript
PUT /national-standards/items/:id
Content-Type: application/json

Body:
{
  "scoring_table": {
    "100": "13.5~18.1",
    "95": "≤13.4;18.2~20.3"
  }
}

Response:
{
  "success": true,
  "data": {...}
}
```

#### 6. 获取统计信息
```javascript
GET /national-standards/statistics?version_id=1

Response:
{
  "success": true,
  "data": {
    "statistics": {
      "小学一年级": {
        "total": 10,
        "male": 5,
        "female": 5
      }
    }
  }
}
```

---

## 数据格式

### 标准数据对象
```javascript
{
  id: Number,                    // 主键ID
  item_code: String,             // 项目代码（如：BMI）
  item_name: String,             // 项目名称（如：体重指数）
  grade: String,                 // 年级（如：小学一年级）
  gender: String,                // 性别（男/女）
  version_id: Number,            // 版本ID
  version_name: String,          // 版本名称（如：2014版）
  version_code: String,          // 版本代码（如：2014）
  scoring_table: Object,         // 评分表（见下）
  created_at: String,            // 创建时间（ISO格式）
  updated_at: String             // 更新时间（ISO格式）
}
```

### 评分表格式
```javascript
{
  "100": "13.5~18.1",           // 100分条件
  "95": "≤13.4;18.2~20.3",      // 95分条件
  "90": "≥20.4",                // 90分条件
  "85": "20.5~22.0",            // 85分条件
  // ... 更多分数档次
}
```

### 条件格式说明
- **范围**：`"13.5~18.1"` - 表示13.5到18.1之间
- **小于等于**：`"≤13.4"` - 表示小于等于13.4
- **大于等于**：`"≥20.4"` - 表示大于等于20.4
- **多条件**：`"≤13.4;18.2~20.3"` - 用分号分隔多个条件
- **精确值**：`"1700.0"` - 单个数值（解析为≥）

---

## 开发指南

### 环境搭建

#### 1. 安装依赖
```bash
cd sports-web
npm install
```

#### 2. 启动开发服务器
```bash
npm run dev
```

#### 3. 访问页面
```
http://localhost:5173/physical-test/test-items
```

### 代码规范

#### 组件命名
- 使用PascalCase：`FilterBar.jsx`
- 文件名与组件名一致

#### 函数命名
- 事件处理：`handle` + 动作：`handleClick`
- 数据获取：`fetch` + 资源：`fetchStandards`
- 工具函数：动词 + 名词：`formatDate`

#### 注释规范
```javascript
/**
 * 组件/函数说明
 * 
 * @param {Type} paramName - 参数说明
 * @returns {Type} 返回值说明
 */
```

### 性能优化

#### 1. 使用React.memo
```javascript
const FilterBar = React.memo(({ filters, onFiltersChange }) => {
  // 组件代码
})
```

#### 2. 使用useCallback
```javascript
const handleRefresh = useCallback(() => {
  fetchStandards()
}, [fetchStandards])
```

#### 3. 使用useMemo
```javascript
const filteredData = useMemo(() => {
  return data.filter(item => item.grade === selectedGrade)
}, [data, selectedGrade])
```

### 错误处理

#### API调用
```javascript
try {
  const data = await getStandards(filters)
  setStandards(data)
} catch (error) {
  console.error('获取数据失败:', error)
  message.error('加载数据失败: ' + error.message)
}
```

#### 用户操作
```javascript
const handleSave = async () => {
  try {
    await updateStandard(id, data)
    message.success('保存成功')
  } catch (error) {
    message.error('保存失败: ' + error.message)
  }
}
```

### 添加新功能

#### 1. 创建组件
```javascript
// components/NewFeature.jsx
import { useState } from 'react'

const NewFeature = ({ data, onChange }) => {
  // 组件逻辑
  return (
    // JSX
  )
}

export default NewFeature
```

#### 2. 集成到主组件
```javascript
// index.jsx
import NewFeature from './components/NewFeature'

// 在主组件中使用
<NewFeature data={data} onChange={handleChange} />
```

#### 3. 添加API接口
```javascript
// services/nationalStandardsService.js
export const newApiMethod = async (params) => {
  try {
    const response = await api.get('/endpoint', { params })
    return response.data.data
  } catch (error) {
    throw error
  }
}
```

---

## 测试指南

### 单元测试

#### 工具函数测试
```javascript
// utils/__tests__/scoringTableParser.test.js
import { parseCondition } from '../scoringTableParser'

describe('parseCondition', () => {
  test('解析范围格式', () => {
    const result = parseCondition('13.5~18.1')
    expect(result[0].type).toBe('range')
    expect(result[0].min).toBe(13.5)
    expect(result[0].max).toBe(18.1)
  })
})
```

### 集成测试

#### 组件测试
```javascript
// components/__tests__/FilterBar.test.jsx
import { render, fireEvent } from '@testing-library/react'
import FilterBar from '../FilterBar'

test('年级选择触发回调', () => {
  const handleChange = jest.fn()
  const { getByRole } = render(
    <FilterBar filters={{}} onFiltersChange={handleChange} />
  )
  
  fireEvent.change(getByRole('combobox'), { target: { value: '小学二年级' } })
  expect(handleChange).toHaveBeenCalled()
})
```

### 手动测试

#### 测试清单
- [ ] 页面加载正常
- [ ] 筛选功能正常
- [ ] 列表展示正常
- [ ] 编辑功能正常
- [ ] 导出功能正常
- [ ] 导入功能正常
- [ ] 验证功能正常
- [ ] 错误处理正常

---

## 常见问题

### Q: 如何调试API请求？
A: 打开浏览器开发者工具 → Network标签 → 查看XHR请求

### Q: 如何查看组件状态？
A: 安装React DevTools扩展 → 选择组件 → 查看Props和State

### Q: 如何优化大列表性能？
A: 考虑使用虚拟滚动（react-window）或分页

### Q: 如何处理并发请求？
A: 使用AbortController取消旧请求，或使用防抖/节流

---

**文档版本：** 1.0  
**最后更新：** 2026-01-16  
**维护者：** 开发团队
