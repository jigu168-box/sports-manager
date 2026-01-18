# 测试项目配置页面使用指南

## 功能概述

测试项目配置页面提供了一个直观、美观的界面来查看和管理国家体质健康标准的测试项目。该页面基于《国家学生体质健康标准（2014年修订）》，包含了从小学一年级到高中三年级共12个年级的完整测试项目数据。

## 页面特点

### 1. 分级展示
- **年级分组概览**：按学段分组展示（小学1-2年级、小学3-4年级、小学5-6年级、初中、高中）
- **统计信息**：每个分组显示测试项目总数
- **视觉设计**：使用不同颜色和图标区分各学段

### 2. 详细配置
- **年级选择**：下拉菜单选择具体年级
- **性别筛选**：切换查看男生或女生的测试项目
- **项目列表**：表格形式展示所有测试项目的详细信息

### 3. 项目信息
每个测试项目包含以下信息：
- **排序**：项目在测试中的顺序
- **项目名称**：如"50米跑"、"肺活量"等
- **项目编码**：系统内部使用的唯一标识
- **单位**：测量单位（秒、cm、次、ml等）
- **权重**：该项目在总分中的占比
- **评分标准**：优秀、良好、及格的具体标准
- **测试方法**：详细的测试操作说明
- **器材要求**：所需的测试设备

### 4. 编辑功能
- 点击"编辑"按钮可修改项目参数
- 支持修改权重、单位、测试方法、评分标准等
- 评分标准使用JSON格式，灵活配置

## 数据结构

### 测试项目数据
```json
{
  "id": 1,
  "item_code": "run_50m",
  "item_name": "50米跑",
  "item_type": "required",
  "grade": "小学一年级",
  "gender": "男",
  "unit": "秒",
  "weight": 20.0,
  "test_method": "标准跑道，站立式起跑，电子计时或秒表计时",
  "equipment_requirements": "标准跑道、电子计时器或秒表",
  "scoring_criteria": {
    "excellent": {"max_time": 10.2},
    "good": {"max_time": 10.8},
    "pass": {"max_time": 11.5}
  },
  "sort_order": 3
}
```

### 评分标准字段说明
- `min_bmi` / `max_bmi`: BMI范围（身高体重项目）
- `min_value`: 最小值（肺活量等，越大越好）
- `max_time`: 最大时间（跑步等，越小越好）
- `min_distance`: 最小距离（跳远等，越大越好）
- `min_count`: 最小次数（跳绳、仰卧起坐等，越多越好）

## API接口

### 1. 获取测试项目列表
```
GET /api/national-standards/items
```

**查询参数：**
- `grade`: 年级筛选（可选）
- `gender`: 性别筛选（可选）
- `version_id`: 版本ID（可选，默认使用最新版本）

**响应示例：**
```json
{
  "success": true,
  "message": "获取测试项目成功",
  "data": {
    "items": [...],
    "total": 148,
    "version_id": 2
  }
}
```

### 2. 获取单个测试项目
```
GET /api/national-standards/items/{item_id}
```

### 3. 更新测试项目
```
PUT /api/national-standards/items/{item_id}
```

**请求体：**
```json
{
  "weight": 20.0,
  "unit": "秒",
  "test_method": "...",
  "equipment_requirements": "...",
  "scoring_criteria": {...},
  "sort_order": 3
}
```

### 4. 获取版本列表
```
GET /api/national-standards/versions
```

### 5. 获取统计信息
```
GET /api/national-standards/statistics
```

## 使用流程

### 查看测试项目
1. 进入"测试项目配置"页面
2. 在年级分组概览中查看各学段的项目统计
3. 选择具体年级和性别
4. 查看该年级性别的所有测试项目

### 编辑测试项目
1. 在项目列表中找到要编辑的项目
2. 点击"编辑"按钮
3. 在弹窗中修改相关参数
4. 注意评分标准使用JSON格式
5. 点击"保存"提交修改

### 评分标准编辑示例

**肺活量（越大越好）：**
```json
{
  "excellent": {"min_value": 1400},
  "good": {"min_value": 1200},
  "pass": {"min_value": 1000}
}
```

**50米跑（越小越好）：**
```json
{
  "excellent": {"max_time": 10.2},
  "good": {"max_time": 10.8},
  "pass": {"max_time": 11.5}
}
```

**身高体重（BMI范围）：**
```json
{
  "excellent": {"min_bmi": 15.3, "max_bmi": 17.2},
  "good": {"min_bmi": 14.8, "max_bmi": 18.0},
  "pass": {"min_bmi": 14.0, "max_bmi": 19.0}
}
```

## 注意事项

1. **权重总和**：同一年级同一性别的所有项目权重总和应为100%
2. **评分标准**：修改评分标准时请确保JSON格式正确
3. **数据一致性**：修改项目参数后，历史测试数据的评分可能会受影响
4. **版本管理**：系统支持多版本标准，当前使用2014年修订版

## 技术实现

### 前端技术栈
- React 18
- Ant Design 5
- Axios

### 后端技术栈
- FastAPI
- SQLAlchemy
- SQLite/PostgreSQL

### 数据库表
- `national_standard_versions`: 标准版本表
- `national_standard_items`: 测试项目表

## 未来扩展

1. **批量编辑**：支持批量修改多个项目的参数
2. **版本切换**：支持在不同版本标准之间切换
3. **导入导出**：支持Excel格式的项目数据导入导出
4. **历史记录**：记录项目配置的修改历史
5. **权限控制**：不同角色有不同的编辑权限

## 相关文件

- 前端组件：`sports-web/src/components/PhysicalTest/TestItemConfig.jsx`
- 后端路由：`sports-api/routes/national_standards.py`
- 数据模型：`sports-api/models_national_standards.py`
- 数据初始化：`add_all_grades_complete.py`
- 数据报告：`test_items_summary.md`
