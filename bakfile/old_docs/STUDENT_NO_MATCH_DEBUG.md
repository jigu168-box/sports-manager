# 学籍号匹配调试指南

## 问题
"没有找到匹配的学生，请检查学籍号是否正确"

## 已修复的内容

### 1. 修改默认索引字段
- **修改前**: 默认使用教育ID
- **修改后**: 默认使用学籍号

### 2. 修改必填字段
- **学籍号**: 改为必填（用于匹配学生）
- **教育ID**: 改为可选
- **测试日期**: 改为可选（不填则使用当前日期）

### 3. 增强调试日志
添加了详细的匹配过程日志，可以看到每个学生的匹配尝试。

## 调试步骤

### 步骤1: 检查Excel文件
确保你的Excel文件包含学籍号列，列名可以是：
- `学籍号`
- `学籍号码`
- `student_no`
- 或包含"学籍"的任何列名

### 步骤2: 刷新页面并重新导入
1. 刷新浏览器页面（F5）
2. 打开控制台（F12）
3. 点击"导入成绩"
4. 选择Excel文件

### 步骤3: 检查字段映射
在映射配置界面：
1. 确认"学籍号"字段已自动匹配到Excel的学籍号列
2. 如果没有自动匹配，手动选择正确的Excel列
3. 确认索引字段选择为"学籍号 (student_no)"

### 步骤4: 查看匹配日志
点击"开始导入"后，查看控制台输出：

```javascript
// 应该看到类似的日志：
=== 学生匹配调试信息 ===
索引字段: studentNo
学生总数: 19
学生列表示例（前3个）: [
  {
    id: 1,
    real_name: "陈一凡",
    student_no: "G110106201906103314",
    education_id: null,
    ...
  },
  ...
]

处理记录: 陈一凡 索引字段: studentNo 索引值: G110106201906103314

尝试匹配: {
  目标值: "G110106201906103314",
  学生姓名: "陈一凡",
  学籍号: "G110106201906103314",
  教育ID: ""
}

✓ 找到匹配学生: 陈一凡 ID: 1
```

## 常见问题

### 问题1: 学籍号格式不一致
**症状**: 日志显示学籍号不匹配
```javascript
尝试匹配: {
  目标值: "G110106201906103314",  // Excel中的值
  学籍号: "g110106201906103314",  // 数据库中的值（小写）
}
```

**原因**: 大小写不一致、有空格、有特殊字符

**解决**: 
1. 检查Excel中的学籍号格式
2. 检查数据库中的学籍号格式
3. 确保两者完全一致（包括大小写）

### 问题2: Excel列名不匹配
**症状**: 映射配置中"学籍号"字段为空

**解决**: 手动选择正确的Excel列

### 问题3: 数据库中没有学籍号
**症状**: 日志显示 `学籍号: ""`

**解决**: 
1. 检查数据库中学生表是否有 `student_no` 字段
2. 检查该字段是否有值

```sql
-- 检查学生表
SELECT id, real_name, student_no, education_id FROM students LIMIT 10;
```

### 问题4: 索引字段选择错误
**症状**: 日志显示 `索引字段: educationId`

**解决**: 在映射配置界面，将索引字段改为"学籍号 (student_no)"

## 手动测试匹配逻辑

在控制台运行以下代码测试匹配：

```javascript
// 1. 获取学生列表
const students = window.__REDUX_DEVTOOLS_EXTENSION__.store.getState().data.students.items

// 2. 查看第一个学生的学籍号
console.log('第一个学生:', students[0])
console.log('学籍号:', students[0].student_no)

// 3. 测试匹配
const testStudentNo = "G110106201906103314" // 替换为你Excel中的学籍号
const matched = students.find(s => 
  String(s.student_no || '').trim() === String(testStudentNo).trim()
)
console.log('匹配结果:', matched)
```

## 如果仍然无法匹配

### 方案1: 使用姓名匹配（临时方案）
如果学籍号确实无法匹配，可以临时使用姓名匹配：

```javascript
// 在 PhysicalTestImportExport.jsx 中修改匹配逻辑
const student = students.items.find(s => {
  const studentName = (s.real_name || s.name || '').trim()
  const targetName = (mappedItem.studentName || '').trim()
  
  // 先尝试学籍号匹配
  if (studentNo && String(s.student_no || '').trim() === String(indexValue).trim()) {
    return true
  }
  
  // 如果学籍号不匹配，尝试姓名匹配
  if (targetName && studentName === targetName) {
    console.warn('⚠️ 使用姓名匹配:', targetName)
    return true
  }
  
  return false
})
```

### 方案2: 导出学生列表对比
```javascript
// 在控制台运行
const students = window.__REDUX_DEVTOOLS_EXTENSION__.store.getState().data.students.items
const studentList = students.map(s => ({
  姓名: s.real_name || s.name,
  学籍号: s.student_no,
  教育ID: s.education_id
}))
console.table(studentList)
```

将这个列表与你的Excel文件对比，找出差异。

## 预期的成功日志

```javascript
=== 学生匹配调试信息 ===
索引字段: studentNo
学生总数: 19

处理记录: 陈一凡 索引字段: studentNo 索引值: G110106201906103314
尝试匹配: {目标值: "G110106201906103314", 学生姓名: "陈一凡", 学籍号: "G110106201906103314", ...}
✓ 找到匹配学生: 陈一凡 ID: 1

处理记录: 韩嘉旭 索引字段: studentNo 索引值: G11011520190531161X
尝试匹配: {目标值: "G11011520190531161X", 学生姓名: "韩嘉旭", 学籍号: "G11011520190531161X", ...}
✓ 找到匹配学生: 韩嘉旭 ID: 2

...

映射后的数据: (19) [{...}, {...}, ...]
清理后的有效数据: (19) [{student_id: 1, ...}, {student_id: 2, ...}, ...]
✓ 清理后的记录: 陈一凡 {student_id: 1, test_date: "2026-01-15", height: 120, ...}
准备导入 19 条记录
```

## 下一步

1. 刷新页面
2. 重新导入
3. 查看控制台的"尝试匹配"日志
4. 将日志发给我，我会帮你分析具体问题
