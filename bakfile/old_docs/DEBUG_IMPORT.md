# 导入调试指南

## 当前问题
批量导入失败，错误信息：`批量导入失败: 批量导入失败`

## 调试步骤

### 1. 查看详细日志
我已经添加了详细的日志。刷新页面后重新导入，查看控制台输出：

#### 应该看到的日志顺序：
```javascript
// 1. 导入组件处理数据
处理记录: 陈一凡 索引字段: studentNo 索引值: G110106201906103314
✓ 找到匹配学生: 陈一凡 ID: 1
映射后的数据: [...]
有效数据: [...]

// 2. 回调函数被调用
handleImportComplete 被调用，数据量: 19
导入数据详情: [
  {
    "student_id": 1,
    "test_date": "2026-01-04",
    "height": 120,
    "weight": 25,
    "vital_capacity": 1500,
    ...
  }
]

// 3. Redux action开始
batchImportRecords 开始，数据量: 19
发送的数据: {
  "tests": [...]
}

// 4. API响应
批量导入响应状态: 200 OK
批量导入成功，返回结果: {...}
```

### 2. 检查关键字段

#### 必填字段检查
每条记录必须包含：
- ✅ `student_id`: 数字类型（数据库ID）
- ✅ `test_date`: 日期字符串（格式：YYYY-MM-DD）

#### 可选字段检查
- `class_id`: 数字类型（可选）
- `height`, `weight`: 浮点数
- `vital_capacity`: 整数
- `run_50m`: 浮点数
- 其他测试项目...

### 3. 常见错误

#### 错误1：student_id缺失
```javascript
// ❌ 错误
{
  "studentName": "陈一凡",
  "test_date": "2026-01-04"
  // 缺少 student_id
}

// ✅ 正确
{
  "student_id": 1,
  "test_date": "2026-01-04"
}
```

#### 错误2：test_date格式错误
```javascript
// ❌ 错误
{
  "student_id": 1,
  "test_date": "2026/01/04"  // 错误的日期格式
}

// ✅ 正确
{
  "student_id": 1,
  "test_date": "2026-01-04"  // YYYY-MM-DD格式
}
```

#### 错误3：数据类型错误
```javascript
// ❌ 错误
{
  "student_id": "1",  // 字符串而不是数字
  "height": "120",    // 字符串而不是数字
}

// ✅ 正确
{
  "student_id": 1,    // 数字
  "height": 120,      // 数字
}
```

#### 错误4：包含不支持的字段
```javascript
// ❌ 可能导致问题
{
  "student_id": 1,
  "test_date": "2026-01-04",
  "testItems": {...},      // 不支持的字段
  "studentName": "陈一凡", // 不支持的字段
  "indexField": "studentNo" // 不支持的字段
}

// ✅ 只发送后端支持的字段
{
  "student_id": 1,
  "class_id": 5,
  "test_date": "2026-01-04",
  "height": 120,
  "weight": 25,
  "vital_capacity": 1500
}
```

### 4. 修复建议

如果看到错误，需要在 `PhysicalTestImportExport.jsx` 中清理数据：

```javascript
// 在发送前清理数据，只保留后端支持的字段
const validData = mappedData
  .filter(item => item.student_id && item.test_date)
  .map(item => ({
    student_id: item.student_id,
    class_id: item.class_id || null,
    test_date: item.test_date,
    test_type: item.test_type || null,
    height: item.height || null,
    weight: item.weight || null,
    vital_capacity: item.vital_capacity || null,
    run_50m: item.run_50m || null,
    run_800m: item.run_800m || null,
    run_1000m: item.run_1000m || null,
    sit_and_reach: item.sit_and_reach || null,
    standing_long_jump: item.standing_long_jump || null,
    pull_up: item.pull_up || null,
    skip_rope: item.skip_rope || null
  }))
```

### 5. 后端日志检查

如果前端日志看起来正常，检查后端日志：

```bash
# 查看后端日志
# 应该在运行后端的终端看到类似输出：
INFO: 用户 admin 开始批量导入 19 条体测记录
INFO: 成功创建体测记录，ID: 1, 总分: 0
...
```

### 6. 数据库验证

导入后检查数据库：

```sql
-- 查看最新的体测记录
SELECT * FROM physical_tests ORDER BY created_at DESC LIMIT 10;

-- 统计记录数
SELECT COUNT(*) FROM physical_tests;

-- 查看特定学生的记录
SELECT * FROM physical_tests WHERE student_id = 1;
```

## 快速测试

### 测试单条记录
在控制台手动测试：

```javascript
// 1. 获取token
const token = localStorage.getItem('access_token')

// 2. 测试单条记录导入
fetch('http://localhost:8002/api/sports/tests/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    student_id: 1,
    test_date: '2026-01-04',
    height: 120,
    weight: 25,
    vital_capacity: 1500
  })
})
.then(r => r.json())
.then(data => console.log('单条导入结果:', data))
.catch(err => console.error('单条导入失败:', err))
```

### 测试批量导入
```javascript
fetch('http://localhost:8002/api/sports/tests/batch-import', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    tests: [
      {
        student_id: 1,
        test_date: '2026-01-04',
        height: 120,
        weight: 25
      }
    ]
  })
})
.then(r => r.json())
.then(data => console.log('批量导入结果:', data))
.catch(err => console.error('批量导入失败:', err))
```

## 预期结果

### 成功的导入
```javascript
// 控制台输出
batchImportRecords 开始，数据量: 19
批量导入响应状态: 200 OK
批量导入成功，返回结果: {
  message: "批量导入完成",
  total: 19,
  success: 19,
  failed: 0,
  success_rate: 100
}
```

### 失败的导入
```javascript
// 控制台输出
batchImportRecords 开始，数据量: 19
批量导入响应状态: 422 Unprocessable Entity
批量导入失败，错误数据: {
  detail: [
    {
      loc: ["body", "tests", 0, "test_date"],
      msg: "field required",
      type: "value_error.missing"
    }
  ]
}
```

## 下一步

1. 刷新页面
2. 重新导入Excel文件
3. 查看控制台的详细日志
4. 将日志复制给我，我会帮你分析问题
