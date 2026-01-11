# 班级编码系统使用示例

## 编码规则说明

你的班级编码系统已经完全实现。编码格式为 `XYGZC`：

- **X**: 校区标识 (1=主校区, 2=分校区)
- **Y**: 年级 (1-9)
- **G**: 分割符 (固定为0)
- **Z**: 校区标识 (与第1位相同)
- **C**: 班级号 (1-9)

## 编码示例

| 编码 | 解析结果 | 说明 |
|------|----------|------|
| 11011 | 一年级主校区1班 | 你提到的示例 |
| 11012 | 一年级主校区2班 | 同年级不同班级 |
| 12011 | 二年级主校区1班 | 不同年级 |
| 21011 | 一年级分校区1班 | 不同校区 |
| 25052 | 五年级分校区2班 | 高年级分校区 |

## 后端使用

### 1. 生成班级编码
```python
from utils.class_code_utils import generate_class_code

# 生成一年级主校区1班编码
code = generate_class_code(1, 1, 1)
print(code)  # 输出: 11011
```

### 2. 解析班级编码
```python
from utils.class_code_utils import parse_class_code

info = parse_class_code("11011")
print(info.full_name)  # 输出: 一年级主校区1班
print(info.campus_name)  # 输出: 主校区
print(info.grade_name)   # 输出: 一年级
print(info.class_name)   # 输出: 1班
```

### 3. 验证班级编码
```python
from utils.class_code_utils import validate_class_code

print(validate_class_code("11011"))  # True
print(validate_class_code("12345"))  # False
```

### 4. 搜索班级编码
```python
from utils.class_code_utils import ClassCodeUtils

results = ClassCodeUtils.search_class_codes("一年级")
for code, info in results:
    print(f"{code}: {info.full_name}")
```

## 前端使用

### 1. 班级编码输入组件
```jsx
import ClassCodeInput from '../components/ClassCode/ClassCodeInput';

function ClassForm() {
  const [classCode, setClassCode] = useState('');
  
  return (
    <ClassCodeInput 
      value={classCode}
      onChange={setClassCode}
      showGenerator={true}  // 显示编码生成器
      showValidator={true}  // 显示验证信息
    />
  );
}
```

### 2. 班级编码搜索组件
```jsx
import ClassCodeSearch from '../components/ClassCode/ClassCodeSearch';

function ClassSelector() {
  const handleSelect = (classInfo) => {
    console.log('选择的班级:', classInfo);
  };
  
  return (
    <ClassCodeSearch 
      onSelect={handleSelect}
      maxResults={10}
    />
  );
}
```

## API 使用

### 1. 生成编码
```javascript
// GET /api/v1/classes/codes/generate?campus_id=1&grade_level=1&class_number=1
const response = await classAPI.generateClassCode(1, 1, 1);
console.log(response.code); // "11011"
```

### 2. 解析编码
```javascript
// GET /api/v1/classes/codes/parse/11011
const response = await classAPI.parseClassCode("11011");
console.log(response.full_name); // "一年级主校区1班"
```

### 3. 验证编码
```javascript
// GET /api/v1/classes/codes/validate/11011
const response = await classAPI.validateClassCode("11011");
console.log(response.is_valid); // true
```

### 4. 搜索编码
```javascript
// GET /api/v1/classes/codes/search?keyword=一年级
const response = await classAPI.searchClassCodes("一年级");
console.log(response.results); // 匹配的班级列表
```

## 数据库操作

### 1. 根据编码查询班级
```python
from crud import class_crud

class_obj = class_crud.get_class_by_code(db, "11011")
if class_obj:
    print(f"找到班级: {class_obj.class_name}")
```

### 2. 创建带编码的班级
```python
from schemas import ClassCreate

class_data = ClassCreate(
    class_name="一年级1班",
    class_code="11011",  # 可选，不提供会自动生成
    grade="一年级",
    grade_level=1,
    academic_year="2025-2026"
)

new_class = class_crud.create_class(db, class_data)
```

## 编码规则验证

### 有效编码示例
- `11011` ✅ 一年级主校区1班
- `12013` ✅ 二年级主校区3班
- `21022` ✅ 一年级分校区2班
- `29019` ✅ 九年级主校区9班

### 无效编码示例
- `12345` ❌ 校区标识不一致 (1≠4)
- `11111` ❌ 分割符不是0
- `01011` ❌ 校区ID无效 (0不是有效校区)
- `1101` ❌ 长度不足5位
- `110111` ❌ 长度超过5位

## 统计功能

### 获取编码统计
```javascript
const stats = await classAPI.getClassCodeStatistics();
console.log('主校区班级数:', stats.by_campus[1].count);
console.log('分校区班级数:', stats.by_campus[2].count);
console.log('总可用编码数:', stats.total_possible_codes);
```

## 实际应用场景

1. **班级创建**: 自动生成唯一编码
2. **班级查询**: 通过编码快速定位班级
3. **数据导入**: 验证编码格式和唯一性
4. **报表生成**: 按校区、年级统计班级
5. **系统集成**: 与其他系统交换班级数据

你的班级编码系统 `11011 = 一年级主校区1班` 已经完全实现并集成到系统中！