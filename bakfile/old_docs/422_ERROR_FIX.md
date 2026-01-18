# 422错误修复说明

## 错误信息
```
Failed to load resource: the server responded with a status of 422 (Unprocessable Content)
/api/sports/tests?page=1&page_size=1000
```

## 问题原因
后端API对 `page_size` 参数有验证限制：
- **最小值**: 1
- **最大值**: 100

前端发送 `page_size=1000` 超过了最大值限制，导致FastAPI返回422验证错误。

## 后端验证代码
```python
# sports-api/middleware/pagination.py
@staticmethod
def get_pagination_params(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),  # ← 最大100
    ...
) -> PaginationParams:
```

## 修复内容

### 1. 限制page_size最大值
**文件**: `sports-web/src/store/physicalTestSlice.js`

```javascript
export const fetchTestRecords = createAsyncThunk(
  'physicalTest/fetchTestRecords',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      queryParams.append('page', params.page || 1)
      
      // 限制page_size最大值为100
      const pageSize = Math.min(params.page_size || params.pageSize || 20, 100)
      queryParams.append('page_size', pageSize)
      
      // ... 其他参数
    }
  }
)
```

### 2. 修改调用代码
**文件**: `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx`

```javascript
// 修复前
const loadTestRecords = useCallback(() => {
  dispatch(fetchTestRecords({ page_size: 1000 })) // ❌ 超过限制
}, [dispatch])

// 修复后
const loadTestRecords = useCallback(() => {
  dispatch(fetchTestRecords({ page: 1, page_size: 100 })) // ✅ 符合限制
}, [dispatch])
```

### 3. 增强错误日志
```javascript
if (!response.ok) {
  const errorText = await response.text()
  console.error('fetchTestRecords 失败:', response.status, response.statusText, errorText)
  throw new Error(`获取体测记录失败: ${response.status} ${response.statusText}`)
}
```

## 测试验证

### 1. 检查控制台
修复后应该看到：
```
fetchTestRecords API调用: http://localhost:8002/api/sports/tests?page=1&page_size=100
fetchTestRecords 返回数据: {items: [...], total: 19, page: 1, page_size: 100}
=== 同步学生和体测数据 ===
体测记录数量: 19
```

### 2. 检查Network标签
- 请求URL: `/api/sports/tests?page=1&page_size=100`
- 状态码: 200 OK（不再是422）
- 响应: 包含items数组和total字段

## 重要限制

### 当前限制
- **每次最多加载100条记录**
- 如果体测记录超过100条，只显示前100条

### 解决方案

#### 方案1：使用筛选条件（推荐）
```javascript
// 按班级筛选
dispatch(fetchTestRecords({ 
  page: 1, 
  page_size: 100,
  class_id: selectedClassId 
}))

// 按年级筛选
dispatch(fetchTestRecords({ 
  page: 1, 
  page_size: 100,
  grade: selectedGrade 
}))
```

#### 方案2：按需加载
只在点击学生时加载该学生的体测记录：
```javascript
const handleStudentSelect = (student) => {
  setSelectedStudent(student)
  // 加载该学生的体测记录
  dispatch(fetchTestRecords({ 
    student_id: student.id,
    page_size: 10 
  }))
}
```

#### 方案3：分页加载（需要修改Redux逻辑）
修改reducer支持追加而不是替换：
```javascript
.addCase(fetchTestRecords.fulfilled, (state, action) => {
  state.testRecords.loading = false
  // 如果是第一页，替换；否则追加
  if (action.payload.page === 1) {
    state.testRecords.items = action.payload.items || []
  } else {
    state.testRecords.items = [
      ...state.testRecords.items,
      ...(action.payload.items || [])
    ]
  }
  state.testRecords.total = action.payload.total || 0
  state.testRecords.currentPage = action.payload.page || 1
})
```

## 相关文件
- `sports-web/src/store/physicalTestSlice.js` - Redux状态管理
- `sports-web/src/components/PhysicalTest/SplitScoreManagement.jsx` - 主界面
- `sports-api/middleware/pagination.py` - 后端分页中间件
- `sports-api/routes/v2/sports/tests.py` - 后端API路由

## 总结
422错误是由于前端发送的 `page_size=1000` 超过了后端的最大值限制（100）。修复方法是在前端限制最大值，并使用合理的分页策略。
