# V1编码系统详细规则文档

## 📋 文档概述

本文档详细描述了V1编码系统的完整规则、解析逻辑和实现细节，基于实际代码实现提供准确的技术参考。

---

## 🏫 V1编码系统完整规则

### 基本格式定义

**V1编码格式**: `X-X-0-X-X` (5位数字)
- 位置1: 学段代码 (1位)
- 位置2: 年级级别 (1位) 
- 位置3: 分隔符 (固定为0)
- 位置4: 校区代码 (1位)
- 位置5: 班级序号 (1位)

**正则表达式**: `^(\d)(\d)0(\d)(\d)$`

**关键特征**: 第3位必须为0，这是V1编码的唯一标识符

### 详细编码规则

#### 1. 学段代码 (第1位)

```
1 = 小学 (Primary School)   - 支持1-6年级
2 = 初中 (Middle School)    - 支持1-3年级 (对应七八九年级)
3 = 高中 (High School)      - 支持1-3年级 (对应高一高二高三)
```

**验证规则**: 必须在 [1, 2, 3] 范围内

#### 2. 年级级别 (第2位)

**重要**: 这里是相对年级级别，不是绝对年级号

```
小学 (学段=1):
  1 = 一年级 (小学1年级)
  2 = 二年级 (小学2年级)
  3 = 三年级 (小学3年级)
  4 = 四年级 (小学4年级)
  5 = 五年级 (小学5年级)
  6 = 六年级 (小学6年级)

初中 (学段=2):
  1 = 七年级 (初中1年级，初一)
  2 = 八年级 (初中2年级，初二)
  3 = 九年级 (初中3年级，初三)

高中 (学段=3):
  1 = 高一 (高中1年级)
  2 = 高二 (高中2年级)
  3 = 高三 (高中3年级)
```

**验证规则**: 
- 学段1: 年级级别必须在 [1,2,3,4,5,6] 范围内
- 学段2: 年级级别必须在 [1,2,3] 范围内
- 学段3: 年级级别必须在 [1,2,3] 范围内

#### 3. 分隔符 (第3位)

```
固定为 0 (V1编码的标识符)
```

**作用**: 
- 区分V1编码与其他编码格式
- 验证编码有效性的关键标志

#### 4. 校区代码 (第4位)

```
1 = 主校区 (Main Campus)
2 = 分校区 (Branch Campus)
3 = 新校区 (New Campus)
4 = 东校区 (East Campus)
5 = 西校区 (West Campus)
6 = 南校区 (South Campus)
7 = 北校区 (North Campus)
```

**验证规则**: 必须在 [1-7] 范围内
**扩展性**: 可根据实际需要增加更多校区

#### 5. 班级序号 (第5位)

```
1-9 = 班级序号 (1班、2班...9班)
```

**验证规则**: 必须在 [1-9] 范围内
**限制**: 不支持两位数班级号，每个年级每个校区最多9个班

### V1编码完整映射表

#### 小学编码示例 (学段=1)

| V1编码 | 学段 | 年级级别 | 分隔符 | 校区 | 班级 | 年级编号 | 年级名称 | 班级名称 | 完整描述 |
|--------|------|----------|--------|------|------|----------|----------|----------|----------|
| **11011** | 1(小学) | 1 | 0 | 1(主校区) | 1 | **11** | 一年级 | 主校区1班 | 小学一年级主校区1班 |
| **11021** | 1(小学) | 1 | 0 | 2(分校区) | 1 | **11** | 一年级 | 分校区1班 | 小学一年级分校区1班 |
| **11031** | 1(小学) | 1 | 0 | 3(新校区) | 1 | **11** | 一年级 | 新校区1班 | 小学一年级新校区1班 |
| **12012** | 1(小学) | 2 | 0 | 1(主校区) | 2 | **12** | 二年级 | 主校区2班 | 小学二年级主校区2班 |
| **13013** | 1(小学) | 3 | 0 | 1(主校区) | 3 | **13** | 三年级 | 主校区3班 | 小学三年级主校区3班 |
| **14014** | 1(小学) | 4 | 0 | 1(主校区) | 4 | **14** | 四年级 | 主校区4班 | 小学四年级主校区4班 |
| **15015** | 1(小学) | 5 | 0 | 1(主校区) | 5 | **15** | 五年级 | 主校区5班 | 小学五年级主校区5班 |
| **16016** | 1(小学) | 6 | 0 | 1(主校区) | 6 | **16** | 六年级 | 主校区6班 | 小学六年级主校区6班 |

#### 初中编码示例 (学段=2)

| V1编码 | 学段 | 年级级别 | 分隔符 | 校区 | 班级 | 年级编号 | 年级名称 | 班级名称 | 完整描述 |
|--------|------|----------|--------|------|------|----------|----------|----------|----------|
| **21011** | 2(初中) | 1 | 0 | 1(主校区) | 1 | **21** | 七年级 | 主校区1班 | 初中七年级主校区1班 |
| **21021** | 2(初中) | 1 | 0 | 2(分校区) | 1 | **21** | 七年级 | 分校区1班 | 初中七年级分校区1班 |
| **22012** | 2(初中) | 2 | 0 | 1(主校区) | 2 | **22** | 八年级 | 主校区2班 | 初中八年级主校区2班 |
| **23013** | 2(初中) | 3 | 0 | 1(主校区) | 3 | **23** | 九年级 | 主校区3班 | 初中九年级主校区3班 |

#### 高中编码示例 (学段=3)

| V1编码 | 学段 | 年级级别 | 分隔符 | 校区 | 班级 | 年级编号 | 年级名称 | 班级名称 | 完整描述 |
|--------|------|----------|--------|------|------|----------|----------|----------|----------|
| **31011** | 3(高中) | 1 | 0 | 1(主校区) | 1 | **31** | 高一 | 主校区1班 | 高中高一主校区1班 |
| **31021** | 3(高中) | 1 | 0 | 2(分校区) | 1 | **31** | 高一 | 分校区1班 | 高中高一分校区1班 |
| **32012** | 3(高中) | 2 | 0 | 1(主校区) | 2 | **32** | 高二 | 主校区2班 | 高中高二主校区2班 |
| **33013** | 3(高中) | 3 | 0 | 1(主校区) | 3 | **33** | 高三 | 主校区3班 | 高中高三主校区3班 |

### 年级编号生成规则

**年级编号 = 学段代码 + 年级级别**

```python
# 年级编号生成示例
学段1 + 年级级别1 = "11" (小学一年级)
学段1 + 年级级别2 = "12" (小学二年级)
学段2 + 年级级别1 = "21" (初中七年级)
学段2 + 年级级别2 = "22" (初中八年级)
学段3 + 年级级别1 = "31" (高中高一)
学段3 + 年级级别2 = "32" (高中高二)
```

### V1编码解析结果数据结构

```python
# 从V1编码 "11011" 解析出的完整数据结构:
{
    # 基础信息
    "original_number": "11011",          # 原始V1编码
    "format_type": "v1_class_code",      # 编码格式类型
    "is_valid": True,                    # 验证结果
    "error_message": None,               # 错误信息 (如果有)
    
    # 核心字段 (用于数据库存储)
    "class_code": "11011",               # 班级编号 (完整5位编码)
    "grade_code": "11",                  # 年级编号 (学段+年级级别)
    "class_name": "主校区1班",            # 班级名称 (校区+班级序号+班)
    "grade_name": "一年级",              # 年级名称
    
    # 详细解析信息
    "segment": 1,                        # 学段 (1=小学, 2=初中, 3=高中)
    "grade_level": 1,                    # 年级级别 (相对于学段的年级)
    "campus_code": "1",                  # 校区代码
    "campus_name": "主校区",             # 校区名称
    "class_number": 1,                   # 班级序号
    "student_sequence": 0,               # 学生序号 (V1编码中无此信息)
    "class_code_full": "11011",          # 完整班级编码 (同class_code)
    
    # 扩展信息
    "school_level": "小学",              # 学校层次
    "academic_year": "2024"              # 学年
}
```

### V1编码验证算法

#### 1. 格式验证

```python
def validate_v1_format(code: str) -> dict:
    """V1编码格式验证"""
    errors = []
    
    # 检查长度
    if len(code) != 5:
        errors.append(f"编码长度错误: {len(code)} (应为5位)")
    
    # 检查是否全为数字
    if not code.isdigit():
        errors.append("编码必须全为数字")
    
    # 检查分隔符
    if len(code) >= 3 and code[2] != '0':
        errors.append(f"分隔符错误: {code[2]} (第3位必须为0)")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }
```

#### 2. 内容验证

```python
def validate_v1_content(code: str) -> dict:
    """V1编码内容验证"""
    if len(code) != 5:
        return {"is_valid": False, "errors": ["编码长度错误"]}
    
    segment = int(code[0])      # 学段
    grade_level = int(code[1])  # 年级级别
    separator = int(code[2])    # 分隔符
    campus = int(code[3])       # 校区
    class_num = int(code[4])    # 班级序号
    
    errors = []
    
    # 验证分隔符
    if separator != 0:
        errors.append(f"分隔符必须为0，当前为: {separator}")
    
    # 验证学段
    if segment not in [1, 2, 3]:
        errors.append(f"无效的学段代码: {segment} (应为1-3)")
        return {"is_valid": False, "errors": errors}
    
    # 验证年级级别
    valid_grades = {
        1: [1, 2, 3, 4, 5, 6],  # 小学1-6年级
        2: [1, 2, 3],           # 初中1-3年级
        3: [1, 2, 3]            # 高中1-3年级
    }
    
    if grade_level not in valid_grades[segment]:
        errors.append(f"无效的年级级别: {grade_level} (学段{segment}应为{valid_grades[segment]})")
    
    # 验证校区
    if campus < 1 or campus > 7:
        errors.append(f"无效的校区代码: {campus} (应为1-7)")
    
    # 验证班级序号
    if class_num < 1 or class_num > 9:
        errors.append(f"无效的班级序号: {class_num} (应为1-9)")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "parsed_data": {
            "segment": segment,
            "grade_level": grade_level,
            "campus": campus,
            "class_number": class_num
        } if len(errors) == 0 else None
    }
```

### V1编码解析器完整实现

```python
class V1CodeParser:
    """V1编码解析器"""
    
    # 学段映射
    SEGMENT_MAP = {
        1: {
            "name": "小学",
            "grades": {
                1: "一年级", 2: "二年级", 3: "三年级",
                4: "四年级", 5: "五年级", 6: "六年级"
            }
        },
        2: {
            "name": "初中",
            "grades": {
                1: "七年级", 2: "八年级", 3: "九年级"
            }
        },
        3: {
            "name": "高中",
            "grades": {
                1: "高一", 2: "高二", 3: "高三"
            }
        }
    }
    
    # 校区映射
    CAMPUS_MAP = {
        1: "主校区", 2: "分校区", 3: "新校区", 4: "东校区",
        5: "西校区", 6: "南校区", 7: "北校区"
    }
    
    def parse(self, code: str) -> dict:
        """解析V1编码"""
        # 格式验证
        format_result = validate_v1_format(code)
        if not format_result["is_valid"]:
            return {
                "is_valid": False,
                "errors": format_result["errors"]
            }
        
        # 内容验证
        content_result = validate_v1_content(code)
        if not content_result["is_valid"]:
            return {
                "is_valid": False,
                "errors": content_result["errors"]
            }
        
        # 解析数据
        data = content_result["parsed_data"]
        segment = data["segment"]
        grade_level = data["grade_level"]
        campus = data["campus"]
        class_number = data["class_number"]
        
        # 生成结果
        grade_code = f"{segment}{grade_level}"
        segment_info = self.SEGMENT_MAP[segment]
        grade_name = segment_info["grades"][grade_level]
        campus_name = self.CAMPUS_MAP[campus]
        class_name = f"{campus_name}{class_number}班"
        
        return {
            "is_valid": True,
            "original_number": code,
            "class_code": code,
            "grade_code": grade_code,
            "class_name": class_name,
            "grade_name": grade_name,
            "segment": segment,
            "grade_level": grade_level,
            "campus_code": str(campus),
            "campus_name": campus_name,
            "class_number": class_number,
            "school_level": segment_info["name"]
        }
```

### V1编码与其他编码格式的区别

| 特征 | V1编码 | 传统6位编码 | 学籍号 |
|------|--------|-------------|--------|
| **格式** | 5位数字 (X-X-0-X-X) | 6位数字 (XX-XX-XX) | G+18位身份证号 |
| **标识符** | 第3位固定为0 | 无固定标识符 | G前缀 |
| **年级表示** | 学段+年级级别 | 直接年级编号 | 不包含年级信息 |
| **校区信息** | 包含校区代码 | 通常不包含 | 不包含 |
| **班级信息** | 包含班级序号 | 包含班级序号 | 不包含 |
| **班级名称** | 校区+班级序号+班 | 年级+班级序号+班 | 不适用 |
| **示例** | 11011 → 主校区1班 | 110101 → 一年级1班1号 | G110106199001010011 |
| **用途** | 班级编号 | 学生编号 | 学生身份标识 |

### 使用场景和最佳实践

#### 1. Excel导入时的处理

```python
# 导入模式1: 直接使用V1编码
excel_data = {
    "班级编号": "11011"  # 系统自动解析出所有班级信息
}

# 导入模式2: 完整字段映射
excel_data = {
    "年级编号": "11",
    "班级编号": "11011", 
    "班级名称": "主校区1班",
    "年级名称": "一年级"
}
```

#### 2. 数据验证流程

```python
def import_with_v1_code(class_code: str):
    # 1. 格式验证
    if not validate_v1_format(class_code)["is_valid"]:
        raise ValueError("V1编码格式错误")
    
    # 2. 内容验证
    validation = validate_v1_content(class_code)
    if not validation["is_valid"]:
        raise ValueError(f"V1编码内容错误: {validation['errors']}")
    
    # 3. 解析编码
    parser = V1CodeParser()
    result = parser.parse(class_code)
    
    # 4. 创建班级
    create_class_from_v1_result(result)
```

#### 3. 错误处理

```python
# 常见错误及处理
common_errors = {
    "11111": "分隔符错误，第3位必须为0",
    "41011": "学段代码错误，应为1-3",
    "17011": "年级级别错误，小学应为1-6",
    "11081": "校区代码错误，应为1-7", 
    "11010": "班级序号错误，应为1-9"
}
```

### 重要注意事项

1. **分隔符是关键**: 第3位的0是V1编码的唯一标识，必须严格验证
2. **年级编号生成**: 年级编号 = 学段代码 + 年级级别，不是简单的年级序号
3. **班级名称格式**: 只显示"校区+班级序号+班"，年级信息单独存储在其他字段
4. **校区扩展性**: 当前支持7个校区，可根据需要扩展到更多
5. **班级数量限制**: 每个年级每个校区最多支持9个班级
6. **学段严格对应**: 严格按照中国教育体系 (小学6年，初中3年，高中3年)
7. **向后兼容**: V1编码与传统编码可以在同一系统中共存

---

## 🔗 相关文件

- `backend/import_service.py`: V1编码解析器完整实现
- `backend/routes/v2/academic/students.py`: V1编码在导入流程中的应用
- `test_v1_parser_fix.py`: V1编码解析器测试

---

*基于实际代码实现 - 最后更新: 2026年1月11日*