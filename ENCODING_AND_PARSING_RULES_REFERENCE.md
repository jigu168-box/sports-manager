# 编码规则和解析规则参考文档

## 📋 文档概述

本文档详细描述了体育教学辅助系统中使用的所有编码规则和解析规则，包括V1编码系统和学籍号解析规则。

**📚 相关文档**:
- [V1编码详细规则文档](V1_ENCODING_DETAILED_RULES.md) - V1编码系统的完整技术规范
- [身份证号自动填充实现总结](ID_CARD_AUTO_FILL_IMPLEMENTATION_SUMMARY.md) - 身份证号功能实现详情

---

## 🏫 V1编码系统规则

> **💡 提示**: 如需查看V1编码的完整技术规范、详细映射表和实现代码，请参考 [V1编码详细规则文档](V1_ENCODING_DETAILED_RULES.md)

### 基本格式

**V1编码格式**: `X-X-0-X-X` (5位数字)
- 位置1: 学段代码 (1位)
- 位置2: 年级代码 (1位) 
- 位置3: 分隔符 (固定为0)
- 位置4: 校区代码 (1位)
- 位置5: 班级序号 (1位)

### 详细编码规则

#### 1. 学段代码 (第1位)
```
1 = 小学 (1-6年级)
2 = 初中 (7-9年级)
3 = 高中 (10-12年级)
```

#### 2. 年级代码 (第2位)
```
小学 (学段=1):
  1 = 一年级
  2 = 二年级
  3 = 三年级
  4 = 四年级
  5 = 五年级
  6 = 六年级

初中 (学段=2):
  1 = 七年级 (初一)
  2 = 八年级 (初二)
  3 = 九年级 (初三)

高中 (学段=3):
  1 = 高一
  2 = 高二
  3 = 高三
```

#### 3. 分隔符 (第3位)
```
固定为 0 (用于区分V1编码格式)
```

#### 4. 校区代码 (第4位)
```
1 = 主校区
2 = 分校区
3 = 新校区
4 = 东校区
5 = 西校区
6 = 南校区
7 = 北校区
```

#### 5. 班级序号 (第5位)
```
1-9 = 班级序号 (1班、2班...9班)
```

### V1编码示例

| V1编码 | 解析结果 | 说明 |
|--------|----------|------|
| `11011` | 小学一年级主校区1班 | 学段1 + 年级1 + 分隔符0 + 主校区1 + 1班 |
| `11021` | 小学一年级分校区1班 | 学段1 + 年级1 + 分隔符0 + 分校区2 + 1班 |
| `12012` | 小学二年级主校区2班 | 学段1 + 年级2 + 分隔符0 + 主校区1 + 2班 |
| `21011` | 初中七年级主校区1班 | 学段2 + 年级1 + 分隔符0 + 主校区1 + 1班 |
| `31011` | 高中高一主校区1班 | 学段3 + 年级1 + 分隔符0 + 主校区1 + 1班 |

### V1编码生成的数据库字段

```python
# 从V1编码 "11011" 生成的字段:
{
    "class_code": "11011",           # 班级编号 (完整5位编码)
    "grade_code": "11",              # 年级编号 (学段+年级)
    "class_name": "主校区1班",        # 班级名称 (校区+班级序号+班)
    "grade": "一年级",               # 年级名称
    "campus_name": "主校区",         # 校区名称
    "segment": 1,                    # 学段 (1=小学)
    "grade_level": 1,                # 年级级别 (1=一年级)
    "class_number": 1                # 班级序号
}
```

---

## 🆔 学籍号解析规则

### 基本格式

**学籍号格式**: `G + 18位身份证号`
- 前缀: 固定字母 `G`
- 主体: 18位标准身份证号码

### 学籍号示例

```
G110106199001010011  →  身份证号: 110106199001010011
G440301198812251234  →  身份证号: 440301198812251234
G320102199501152345  →  身份证号: 320102199501152345
```

### 身份证号解析规则

#### 身份证号结构 (18位)
```
位置 1-2:   省份代码
位置 3-4:   城市代码  
位置 5-6:   区县代码
位置 7-10:  出生年份 (4位)
位置 11-12: 出生月份 (2位)
位置 13-14: 出生日期 (2位)
位置 15-17: 顺序码 (3位)
位置 18:    校验码 (1位，可能是X)
```

#### 从身份证号提取的信息

```python
# 示例: 身份证号 "110106199001010011"
{
    "province_code": "11",           # 省份代码 (北京市)
    "city_code": "01",               # 城市代码
    "district_code": "06",           # 区县代码
    "birth_year": "1990",            # 出生年份
    "birth_month": "01",             # 出生月份
    "birth_day": "01",               # 出生日期
    "birth_date": "1990-01-01",      # 完整出生日期
    "gender": "male",                # 性别 (奇数=男，偶数=女)
    "age": 34,                       # 年龄 (根据当前日期计算)
    "province": "北京市"             # 省份名称
}
```

#### 省份代码映射 (部分)

```python
PROVINCE_MAP = {
    "11": "北京市",
    "12": "天津市",
    "13": "河北省",
    "21": "辽宁省",
    "31": "上海市",
    "32": "江苏省",
    "33": "浙江省",
    "34": "安徽省",
    "35": "福建省",
    "36": "江西省",
    "37": "山东省",
    "41": "河南省",
    "42": "湖北省",
    "43": "湖南省",
    "44": "广东省",
    "50": "重庆市",
    "51": "四川省",
    "61": "陕西省",
    # ... 更多省份
}
```

---

## 🔧 解析器实现

### V1编码解析器

```python
def parse_v1_code(v1_code: str) -> dict:
    """
    解析V1编码
    
    Args:
        v1_code: 5位V1编码 (如: "11011")
        
    Returns:
        dict: 解析结果
    """
    if len(v1_code) != 5 or not v1_code.isdigit():
        return {"is_valid": False, "error": "V1编码格式错误"}
    
    segment = int(v1_code[0])      # 学段
    grade_level = int(v1_code[1])  # 年级级别
    separator = int(v1_code[2])    # 分隔符
    campus = int(v1_code[3])       # 校区
    class_num = int(v1_code[4])    # 班级序号
    
    # 验证分隔符
    if separator != 0:
        return {"is_valid": False, "error": "分隔符必须为0"}
    
    # 验证学段
    if segment not in [1, 2, 3]:
        return {"is_valid": False, "error": "学段代码无效"}
    
    # 验证年级级别
    segment_grades = {1: [1,2,3,4,5,6], 2: [1,2,3], 3: [1,2,3]}
    if grade_level not in segment_grades[segment]:
        return {"is_valid": False, "error": "年级代码无效"}
    
    # 验证校区和班级
    if campus < 1 or campus > 7:
        return {"is_valid": False, "error": "校区代码无效"}
    if class_num < 1 or class_num > 9:
        return {"is_valid": False, "error": "班级序号无效"}
    
    # 生成结果
    grade_code = f"{segment}{grade_level}"
    campus_names = {1:"主校区", 2:"分校区", 3:"新校区", 4:"东校区", 5:"西校区", 6:"南校区", 7:"北校区"}
    
    segment_info = {
        1: {"name": "小学", "grades": {1:"一年级", 2:"二年级", 3:"三年级", 4:"四年级", 5:"五年级", 6:"六年级"}},
        2: {"name": "初中", "grades": {1:"七年级", 2:"八年级", 3:"九年级"}},
        3: {"name": "高中", "grades": {1:"高一", 2:"高二", 3:"高三"}}
    }
    
    return {
        "is_valid": True,
        "class_code": v1_code,
        "grade_code": grade_code,
        "class_name": f"{campus_names[campus]}{class_num}班",
        "grade_name": segment_info[segment]["grades"][grade_level],
        "campus_name": campus_names[campus],
        "segment": segment,
        "grade_level": grade_level,
        "class_number": class_num
    }
```

### 学籍号解析器

```python
def parse_student_no(student_no: str) -> dict:
    """
    解析学籍号
    
    Args:
        student_no: 学籍号 (如: "G110106199001010011")
        
    Returns:
        dict: 解析结果
    """
    if not student_no or len(student_no) != 19:
        return {"is_valid": False, "error": "学籍号长度错误"}
    
    if not student_no.startswith('G'):
        return {"is_valid": False, "error": "学籍号必须以G开头"}
    
    id_card = student_no[1:]  # 提取身份证号
    
    # 验证身份证号格式
    if len(id_card) != 18:
        return {"is_valid": False, "error": "身份证号长度错误"}
    
    # 提取信息
    try:
        province_code = id_card[:2]
        birth_year = int(id_card[6:10])
        birth_month = int(id_card[10:12])
        birth_day = int(id_card[12:14])
        gender_code = int(id_card[16])
        
        # 计算年龄
        from datetime import date
        today = date.today()
        birth_date = date(birth_year, birth_month, birth_day)
        age = today.year - birth_year
        if today.month < birth_month or (today.month == birth_month and today.day < birth_day):
            age -= 1
        
        # 省份映射
        province_map = {
            "11": "北京市", "12": "天津市", "13": "河北省", "21": "辽宁省",
            "31": "上海市", "32": "江苏省", "33": "浙江省", "44": "广东省"
            # ... 更多省份
        }
        
        return {
            "is_valid": True,
            "student_no": student_no,
            "id_card": id_card,
            "birth_date": birth_date,
            "gender": "male" if gender_code % 2 == 1 else "female",
            "age": age,
            "province": province_map.get(province_code, f"未知省份({province_code})")
        }
        
    except (ValueError, IndexError) as e:
        return {"is_valid": False, "error": f"身份证号解析失败: {str(e)}"}
```

---

## 📊 使用场景

### 1. 导入Excel时的字段映射

#### 完整字段映射模式
```python
# Excel列 → 数据库字段
{
    "年级编号": "grade_code",      # 直接使用 (如: "11")
    "班级编号": "class_code",      # 直接使用 (如: "11011")
    "班级名称": "class_name",      # 直接使用 (如: "主校区1班")
    "年级名称": "grade_name",      # 直接使用 (如: "一年级")
    "学籍号": "student_no",       # 用于提取身份证号
    "身份证号": "id_card"         # 可选，会自动填充
}
```

#### 班级编号解析模式
```python
# 只需要班级编号，其他信息自动解析
{
    "班级编号": "11011"  # 自动解析出年级编号、班级名称、年级名称等
}
```

#### 学籍号解析模式
```python
# 只需要学籍号，自动提取身份证号和个人信息
{
    "学籍号": "G110106199001010011"  # 自动提取身份证号和出生日期、性别等
}
```

### 2. 数据验证规则

#### V1编码验证
```python
def validate_v1_code(code: str) -> bool:
    """验证V1编码格式"""
    if len(code) != 5 or not code.isdigit():
        return False
    if code[2] != '0':  # 分隔符必须为0
        return False
    if int(code[0]) not in [1, 2, 3]:  # 学段验证
        return False
    return True
```

#### 学籍号验证
```python
def validate_student_no(student_no: str) -> bool:
    """验证学籍号格式"""
    if len(student_no) != 19:
        return False
    if not student_no.startswith('G'):
        return False
    id_card = student_no[1:]
    return validate_id_card(id_card)  # 使用身份证验证工具
```

---

## 🎯 快速参考

### V1编码快速解码表

| 编码 | 学段 | 年级 | 校区 | 班级 | 完整描述 |
|------|------|------|------|------|----------|
| 11011 | 小学 | 一年级 | 主校区 | 1班 | 小学一年级主校区1班 |
| 11021 | 小学 | 一年级 | 分校区 | 1班 | 小学一年级分校区1班 |
| 12012 | 小学 | 二年级 | 主校区 | 2班 | 小学二年级主校区2班 |
| 21011 | 初中 | 七年级 | 主校区 | 1班 | 初中七年级主校区1班 |
| 31011 | 高中 | 高一 | 主校区 | 1班 | 高中高一主校区1班 |

### 学籍号快速解析

| 学籍号 | 身份证号 | 出生日期 | 性别 | 省份 |
|--------|----------|----------|------|------|
| G110106199001010011 | 110106199001010011 | 1990-01-01 | 男 | 北京市 |
| G320102199501152345 | 320102199501152345 | 1995-01-15 | 女 | 江苏省 |
| G440301198812251234 | 440301198812251234 | 1988-12-25 | 男 | 广东省 |

---

## 📝 注意事项

1. **V1编码**: 第3位必须是0，这是V1格式的标识符
2. **学籍号**: 必须以G开头，后跟18位有效身份证号
3. **容错处理**: 即使身份证号验证失败，也会保存提取的身份证号
4. **字段优先级**: 如果Excel中已有身份证号，不会被学籍号提取的身份证号覆盖
5. **年级转换**: 支持年级名称与年级编号的双向转换

---

## 🔗 相关文件

- `backend/import_service.py`: V1编码解析器实现
- `backend/utils/id_card_utils.py`: 身份证号解析工具
- `backend/routes/v2/academic/students.py`: 导入流程和字段映射
- `test_id_card_auto_fill.py`: 功能测试脚本

---

*最后更新: 2026年1月11日*