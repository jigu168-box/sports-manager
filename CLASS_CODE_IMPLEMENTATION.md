# 班级编码系统实现文档

## 概述

根据你的需求，我已经为体育教学辅助系统实现了完整的班级编码映射和识别逻辑。

## 编码规则

### 格式：XYGZC (5位数字)
- **X**: 校区标识 (1=主校区, 2=分校区)
- **Y**: 年级 (1-9)
- **G**: 分割符 (固定为0)
- **Z**: 校区标识 (与第1位相同)
- **C**: 班级号 (1-9)

### 示例
- `11011` = 一年级主校区1班
- `12013` = 二年级主校区3班
- `25052` = 五年级分校区2班

## 实现的功能

### 1. 后端实现

#### 核心工具类 (`backend/utils/class_code_utils.py`)
- `ClassCodeUtils` 类提供完整的编码处理功能
- `generate_class_code()` - 生成班级编码
- `parse_class_code()` - 解析班级编码
- `validate_class_code()` - 验证编码格式
- `search_class_codes()` - 搜索班级编码
- `get_class_statistics()` - 获取统计信息

#### 数据库模型更新 (`backend/models.py`)
- 为 `Class` 模型添加了 `class_code` 字段
- 支持唯一索引和查询优化

#### API路由扩展 (`backend/routes/classes.py`)
新增班级编码相关API端点：
- `GET /api/v1/classes/codes/generate` - 生成编码
- `GET /api/v1/classes/codes/parse/{code}` - 解析编码
- `GET /api/v1/classes/codes/validate/{code}` - 验证编码
- `GET /api/v1/classes/codes/search` - 搜索编码
- `GET /api/v1/classes/codes/statistics` - 统计信息
- `GET /api/v1/classes/code/{code}` - 根据编码获取班级

#### CRUD操作增强 (`backend/crud.py`)
- 支持根据班级编码查询班级
- 创建班级时自动生成编码
- 编码唯一性验证
- 支持按校区过滤班级

### 2. 前端实现

#### 班级编码输入组件 (`frontend/src/components/ClassCode/ClassCodeInput.jsx`)
- 支持手动输入和自动生成编码
- 实时验证编码格式
- 可视化编码生成器
- 显示编码对应的班级信息

#### 班级编码搜索组件 (`frontend/src/components/ClassCode/ClassCodeSearch.jsx`)
- 支持关键词搜索班级编码
- 实时搜索结果显示
- 可选择搜索结果

#### 班级编码管理页面 (`frontend/src/pages/ClassCodeManagement.jsx`)
- 完整的班级管理界面
- 支持编码的创建、编辑、删除
- 统计信息展示
- 多维度过滤和搜索

#### API服务更新 (`frontend/src/services/api.js`)
- 完整的班级编码API调用封装
- 支持所有编码相关操作

### 3. 数据库迁移

#### 迁移脚本 (`backend/migrations/add_class_code.py`)
- 为现有班级表添加编码字段
- 为现有班级自动生成编码
- 验证生成的编码

## 使用方法

### 1. 生成班级编码

```python
from utils.class_code_utils import generate_class_code

# 生成一年级主校区1班的编码
code = generate_class_code(1, 1, 1)  # 返回 "11011"
```

### 2. 解析班级编码

```python
from utils.class_code_utils import parse_class_code

# 解析编码
info = parse_class_code("11011")
print(info.full_name)  # "一年级主校区1班"
```

### 3. 验证班级编码

```python
from utils.class_code_utils import validate_class_code

# 验证编码格式
is_valid = validate_class_code("11011")  # True
```

### 4. 前端使用

```jsx
import ClassCodeInput from '../components/ClassCode/ClassCodeInput';

// 在表单中使用
<ClassCodeInput 
  value={classCode}
  onChange={setClassCode}
  showGenerator={true}
  showValidator={true}
/>
```

## 编码映射示例

| 编码 | 校区 | 年级 | 班级 | 完整名称 |
|------|------|------|------|----------|
| 11011 | 主校区 | 1年级 | 1班 | 一年级主校区1班 |
| 11012 | 主校区 | 1年级 | 2班 | 一年级主校区2班 |
| 12011 | 主校区 | 2年级 | 1班 | 二年级主校区1班 |
| 21011 | 分校区 | 1年级 | 1班 | 一年级分校区1班 |
| 25052 | 分校区 | 5年级 | 2班 | 五年级分校区2班 |

## 特性

### ✅ 已实现的功能
- 班级编码自动生成
- 编码格式验证
- 编码解析和映射
- 数据库集成
- 前端组件
- API接口
- 搜索功能
- 统计分析

### 🔧 技术特点
- 编码唯一性保证
- 自动冲突处理
- 批量操作支持
- 实时验证
- 用户友好界面
- 完整的错误处理

### 📊 统计功能
- 按校区统计班级数量
- 按年级统计分布
- 编码使用情况
- 可用编码数量

## 部署说明

1. **运行数据库迁移**（如果Python环境可用）：
   ```bash
   cd backend
   python migrations/add_class_code.py
   ```

2. **手动添加字段**（如果迁移脚本无法运行）：
   ```sql
   ALTER TABLE classes ADD COLUMN class_code VARCHAR(10) UNIQUE;
   CREATE INDEX idx_classes_class_code ON classes(class_code);
   ```

3. **重启后端服务**以加载新的API路由

4. **前端无需额外配置**，组件已经集成

## 测试

运行测试脚本验证编码逻辑：
```bash
cd backend
python test_class_code.py
```

## 总结

班级编码系统已经完全实现，包括：
- 完整的编码生成和解析逻辑
- 数据库集成和API接口
- 用户友好的前端组件
- 管理界面和搜索功能

系统支持你提到的编码规则（11011 = 一年级主校区1班），并提供了灵活的扩展能力。所有组件都已经集成到现有的体育教学辅助系统中。