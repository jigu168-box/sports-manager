# 体育教学辅助系统文档索引

## 📚 文档导航

本索引提供系统所有技术文档的快速访问入口。

---

## 🔧 核心技术规范

### 编码规则和解析规则
- **[编码规则和解析规则参考文档](ENCODING_AND_PARSING_RULES_REFERENCE.md)** - 系统编码规则总览
- **[V1编码详细规则文档](V1_ENCODING_DETAILED_RULES.md)** - V1编码系统完整技术规范

### 功能实现总结
- **[身份证号自动填充实现总结](ID_CARD_AUTO_FILL_IMPLEMENTATION_SUMMARY.md)** - 身份证号功能实现详情

---

## 📋 V1编码系统快速参考

### 基本格式
```
V1编码: X-X-0-X-X (5位数字)
格式: [学段][年级级别][0][校区][班级]
示例: 11011 → 小学一年级主校区1班
```

### 核心规则
- **学段**: 1=小学, 2=初中, 3=高中
- **年级级别**: 相对于学段的年级 (1-6 for 小学, 1-3 for 初中/高中)
- **分隔符**: 固定为0 (V1编码标识符)
- **校区**: 1=主校区, 2=分校区, 3=新校区, 4-7=其他校区
- **班级**: 1-9 (班级序号)

### 年级编号生成
```
年级编号 = 学段代码 + 年级级别
小学一年级: 1 + 1 = "11"
初中七年级: 2 + 1 = "21"
高中高一: 3 + 1 = "31"
```

---

## 🆔 学籍号解析快速参考

### 基本格式
```
学籍号: G + 18位身份证号
示例: G110106199001010011
提取: 110106199001010011 (身份证号)
```

### 自动填充信息
- **身份证号**: 从学籍号中提取
- **出生日期**: 从身份证号解析
- **性别**: 从身份证号解析 (第17位奇偶性)
- **籍贯**: 从身份证号前6位地区代码解析

---

## 🔍 导入模式说明

### 1. 完整字段映射模式
Excel包含所有字段，直接映射到数据库
```
年级编号 → grade_code
班级编号 → class_code  
班级名称 → class_name
年级名称 → grade_name
```

### 2. 班级编号解析模式
只需班级编号，自动解析其他信息
```
班级编号: 11011
自动生成: 年级编号(11), 班级名称(主校区1班), 年级名称(一年级)
```

### 3. 学籍号解析模式
从学籍号提取身份证号和个人信息
```
学籍号: G110106199001010011
自动提取: 身份证号, 出生日期, 性别, 籍贯
```

---

## 🧪 测试文档

### 功能测试脚本
- `test_id_card_auto_fill.py` - 身份证号自动填充功能测试
- `test_complete_import_with_id_card.py` - 完整导入流程测试
- `test_v1_parser_fix.py` - V1编码解析器测试

### 测试数据示例
```python
# V1编码测试数据
test_v1_codes = ["11011", "21021", "31031"]

# 学籍号测试数据  
test_student_nos = [
    "G110106199001010011",  # 北京
    "G320102199501152345",  # 江苏
    "G440301198812251234"   # 广东
]
```

---

## 🛠️ 核心实现文件

### 后端核心文件
- `backend/import_service.py` - V1编码解析器实现
- `backend/utils/id_card_utils.py` - 身份证号解析工具
- `backend/routes/v2/academic/students.py` - 学生导入API和数据处理

### 前端核心文件
- `frontend/src/components/ImportExport/SmartImportExportV2.jsx` - 智能导入组件

---

## 📊 数据库字段映射

### 学生表 (students)
```sql
student_no      VARCHAR(50)   -- 学籍号 (G+身份证号)
real_name       VARCHAR(100)  -- 姓名
id_card         VARCHAR(18)   -- 身份证号 (自动提取)
birth_date      DATE          -- 出生日期 (自动填充)
gender          ENUM          -- 性别 (自动填充)
ethnicity       VARCHAR(50)   -- 民族
home_address    VARCHAR(200)  -- 家庭住址 (自动填充籍贯)
```

### 班级表 (classes)
```sql
class_code      VARCHAR(10)   -- 班级编号 (V1编码)
grade_code      VARCHAR(10)   -- 年级编号 (学段+年级级别)
class_name      VARCHAR(100)  -- 班级名称 (校区+班级序号+班)
grade           VARCHAR(50)   -- 年级名称 (一年级/七年级/高一)
academic_year   VARCHAR(10)   -- 学年
```

### 学生-班级关联表 (student_class_relations)
```sql
student_id      INT           -- 学生ID
class_id        INT           -- 班级ID
academic_year   VARCHAR(10)   -- 学年
is_current      TINYINT       -- 是否当前班级
```

---

## 🚀 快速开始

### 1. 导入学生数据
```python
# 准备Excel数据
excel_data = [
    {
        "姓名": "张三",
        "学籍号": "G110106199001010011",
        "班级编号": "11011"
    }
]

# 调用导入API
POST /api/v2/students/batch-import
{
    "students": excel_data,
    "mode": "incremental",
    "auto_create_classes": true
}
```

### 2. 验证导入结果
```python
# 检查学生信息
GET /api/v2/students/

# 验证字段填充
- 身份证号: 从学籍号自动提取
- 班级信息: 从V1编码自动解析
- 个人信息: 从身份证号自动填充
```

---

## 📞 技术支持

如有技术问题，请参考相应的详细文档或查看测试脚本中的示例代码。

---

*文档索引 - 最后更新: 2026年1月11日*