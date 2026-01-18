# 体测成绩导入问题修复记录

## 问题描述
导入成绩后，数据不显示在UI中。

## 已完成的修复

### 1. API路径修复 ✓
- 修改了所有API调用从 `/api/v2` 改为 `/api`
- 修复了 `fetchTestRecords` 的API路径

### 2. Token认证修复 ✓
- 所有API调用使用 `access_token` 而不是 `v2_token`

### 3. 学生匹配修复 ✓
- 支持通过 `student_no` (学籍号) 匹配学生
- 支持通过 `education_id` (教育ID) 匹配学生
- 成功匹配所有19条记录

### 4. 数据格式转换 ✓
- 前端字段名转换为后端snake_case格式
- 添加 `student_id` (数据库ID) 字段
- 性别转换为 'male'/'female'

### 5. 调试日志增强 ✓
- 在 `fetchTestRecords` 中添加详细日志
- 在 `synchronizedData` 中添加数据同步日志
- 使用 `student_id` 作为主键匹配体测记录

## 当前问题分析

### 数据库Schema vs 前端数据结构
**发现关键问题**：数据库表结构与前端数据格式不匹配！

#### 数据库表结构 (PhysicalTest model)
```python
class PhysicalTest(Base):
    student_id = Column(Integer)
    test_date = Column(Date)
    height = Column(Float)
    weight = Column(Float)
    vital_capacity = Column(Integer)
    run_50m = Column(Float)
    run_800m = Column(Integer)
    run_1000m = Column(Integer)
    sit_and_reach = Column(Float)
    standing_long_jump = Column(Integer)
    pull_up = Column(Integer)
    skip_rope = Column(Integer)
    # ... 没有 test_items JSON 字段！
```

#### 前端期望的数据结构
```javascript
{
  student_id: 1,
  test_date: '2026-01-04',
  testItems: {  // ❌ 这个字段在数据库中不存在！
    height: 120,
    weight: 25,
    vitalCapacity: 1500
  }
}
```

### 根本原因
1. **数据库表使用独立列**存储每个测试项目（height, weight, vital_capacity等）
2. **前端代码期望JSON字段**（testItems对象）
3. **导入的数据已经正确转换**为snake_case独立字段
4. **但UI渲染代码**期望从 `testItems` 对象读取数据

## 解决方案

### ✅ 已实施：修改前端UI渲染逻辑
修改了 `SplitScoreManagement.jsx` 中的 `synchronizedData`，将数据库的独立字段转换为前端期望的 `testItems` 对象格式。

**实施的代码**：
```javascript
const synchronizedData = useMemo(() => {
  const testRecordsMap = new Map()
  ;(testRecords.items || []).forEach(record => {
    const studentId = record.student_id
    if (studentId) {
      // 将数据库的独立字段转换为 testItems 对象
      const testItems = {}
      if (record.height !== null) testItems.height = record.height
      if (record.weight !== null) testItems.weight = record.weight
      if (record.vital_capacity !== null) testItems.vitalCapacity = record.vital_capacity
      if (record.run_50m !== null) testItems.run50m = record.run_50m
      if (record.run_800m !== null) testItems.run800m = record.run_800m
      if (record.run_1000m !== null) testItems.run1000m = record.run_1000m
      if (record.sit_and_reach !== null) testItems.sitAndReach = record.sit_and_reach
      if (record.standing_long_jump !== null) testItems.standingLongJump = record.standing_long_jump
      if (record.pull_up !== null) testItems.pullUps = record.pull_up
      if (record.skip_rope !== null) testItems.ropeSkipping = record.skip_rope
      
      testRecordsMap.set(studentId, {
        ...record,
        testItems: testItems
      })
    }
  })
  // ... 其余代码
}, [testRecords, students.items])
```

**关键改进**：
1. 使用 `student_id` 作为主键匹配（而不是 education_id）
2. 将数据库的 snake_case 字段转换为前端的 camelCase
3. 只包含非空值的测试项目
4. 添加详细的调试日志

## 下一步操作
1. ✅ 修改 `synchronizedData` 的数据转换逻辑
2. ✅ 添加调试日志验证数据流
3. ✅ 修复 `fetchTestRecords` 的参数名（page_size）
4. 测试导入后数据是否正确显示
5. 验证编辑功能是否正常工作

## 测试检查清单
- [ ] 导入19条记录成功
- [ ] 学生列表显示"已测"状态
- [ ] 点击学生显示成绩详情
- [ ] 成绩明细表显示各项成绩
- [ ] 编辑成绩功能正常
- [ ] 刷新页面后数据仍然存在

## 相关文件
- `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx` - 主界面
- `sports-web/src/components/PhysicalTest/PhysicalTestImportExport.jsx` - 导入组件
- `sports-web/src/store/physicalTestSlice.js` - Redux状态管理
- `sports-api/routes/v2/sports/tests.py` - 后端API
- `sports-api/models.py` - 数据库模型
- `sports-api/crud.py` - CRUD操作
