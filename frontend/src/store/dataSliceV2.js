// 数据管理V2版本 - 学生和班级数据
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { academicV2Service } from '../services'

// 异步thunks - 学生管理
export const fetchStudentsV2 = createAsyncThunk(
  'dataV2/fetchStudents',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('获取学生列表V2:', params)
      const response = await academicV2Service.students.getList(params)
      return response
    } catch (error) {
      console.error('获取学生列表失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const createStudentV2 = createAsyncThunk(
  'dataV2/createStudent',
  async (studentData, { rejectWithValue }) => {
    try {
      console.log('创建学生V2:', studentData)
      const response = await academicV2Service.students.create(studentData)
      return response
    } catch (error) {
      console.error('创建学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateStudentV2 = createAsyncThunk(
  'dataV2/updateStudent',
  async ({ studentId, studentData }, { rejectWithValue }) => {
    try {
      console.log('更新学生V2:', studentId, studentData)
      const response = await academicV2Service.students.update(studentId, studentData)
      return response
    } catch (error) {
      console.error('更新学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteStudentV2 = createAsyncThunk(
  'dataV2/deleteStudent',
  async (studentId, { rejectWithValue }) => {
    try {
      console.log('删除学生V2:', studentId)
      await academicV2Service.students.delete(studentId)
      return studentId
    } catch (error) {
      console.error('删除学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteAllStudentsV2 = createAsyncThunk(
  'dataV2/deleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('清空所有学生V2')
      const response = await academicV2Service.students.deleteAll()
      return response
    } catch (error) {
      console.error('清空学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const permanentlyDeleteAllStudentsV2 = createAsyncThunk(
  'dataV2/permanentlyDeleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('永久删除所有学生V2')
      const response = await academicV2Service.students.permanentDeleteAll()
      return response
    } catch (error) {
      console.error('永久删除学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 异步thunks - 班级管理
export const fetchClassesV2 = createAsyncThunk(
  'dataV2/fetchClasses',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('获取班级列表V2:', params)
      const response = await academicV2Service.classes.getList(params)
      return response
    } catch (error) {
      console.error('获取班级列表失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const createClassV2 = createAsyncThunk(
  'dataV2/createClass',
  async (classData, { rejectWithValue }) => {
    try {
      console.log('创建班级V2:', classData)
      const response = await academicV2Service.classes.create(classData)
      return response
    } catch (error) {
      console.error('创建班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateClassV2 = createAsyncThunk(
  'dataV2/updateClass',
  async ({ classId, classData }, { rejectWithValue }) => {
    try {
      console.log('更新班级V2:', classId, classData)
      const response = await academicV2Service.classes.update(classId, classData)
      return response
    } catch (error) {
      console.error('更新班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteClassV2 = createAsyncThunk(
  'dataV2/deleteClass',
  async (classId, { rejectWithValue }) => {
    try {
      console.log('删除班级V2:', classId)
      await academicV2Service.classes.delete(classId)
      return classId
    } catch (error) {
      console.error('删除班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 初始状态
const initialState = {
  // 学生数据
  students: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
  
  // 班级数据
  classes: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
  
  // 当前选中的数据
  selectedStudent: null,
  selectedClass: null,
  
  // API版本标识
  apiVersion: 'v2'
}

// 创建slice
const dataSliceV2 = createSlice({
  name: 'dataV2',
  initialState,
  reducers: {
    // 设置选中的学生
    setSelectedStudent: (state, action) => {
      state.selectedStudent = action.payload
    },
    
    // 设置选中的班级
    setSelectedClass: (state, action) => {
      state.selectedClass = action.payload
    },
    
    // 清除学生错误
    clearStudentsError: (state) => {
      state.students.error = null
    },
    
    // 清除班级错误
    clearClassesError: (state) => {
      state.classes.error = null
    },
    
    // 重置学生数据
    resetStudents: (state) => {
      state.students = initialState.students
    },
    
    // 重置班级数据
    resetClasses: (state) => {
      state.classes = initialState.classes
    }
  },
  extraReducers: (builder) => {
    builder
      // 获取学生列表
      .addCase(fetchStudentsV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(fetchStudentsV2.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = action.payload.items || []
        state.students.total = action.payload.total || 0
        state.students.page = action.payload.page || 1
        console.log('学生列表更新成功V2:', state.students)
      })
      .addCase(fetchStudentsV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 创建学生
      .addCase(createStudentV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(createStudentV2.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items.unshift(action.payload)
        state.students.total += 1
        console.log('学生创建成功V2:', action.payload)
      })
      .addCase(createStudentV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 更新学生
      .addCase(updateStudentV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(updateStudentV2.fulfilled, (state, action) => {
        state.students.loading = false
        const index = state.students.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.students.items[index] = action.payload
        }
        console.log('学生更新成功V2:', action.payload)
      })
      .addCase(updateStudentV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 删除学生
      .addCase(deleteStudentV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(deleteStudentV2.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = state.students.items.filter(item => item.id !== action.payload)
        state.students.total -= 1
        console.log('学生删除成功V2:', action.payload)
      })
      .addCase(deleteStudentV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 清空所有学生
      .addCase(deleteAllStudentsV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(deleteAllStudentsV2.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = []
        state.students.total = 0
        state.students.page = 1
        console.log('学生清空成功V2:', action.payload)
      })
      .addCase(deleteAllStudentsV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 永久删除所有学生
      .addCase(permanentlyDeleteAllStudentsV2.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(permanentlyDeleteAllStudentsV2.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = []
        state.students.total = 0
        state.students.page = 1
        console.log('学生永久删除成功V2:', action.payload)
      })
      .addCase(permanentlyDeleteAllStudentsV2.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 获取班级列表
      .addCase(fetchClassesV2.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(fetchClassesV2.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items = action.payload.items || []
        state.classes.total = action.payload.total || 0
        state.classes.page = action.payload.page || 1
        console.log('班级列表更新成功V2:', state.classes)
      })
      .addCase(fetchClassesV2.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 创建班级
      .addCase(createClassV2.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(createClassV2.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items.unshift(action.payload)
        state.classes.total += 1
        console.log('班级创建成功V2:', action.payload)
      })
      .addCase(createClassV2.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 更新班级
      .addCase(updateClassV2.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(updateClassV2.fulfilled, (state, action) => {
        state.classes.loading = false
        const index = state.classes.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.classes.items[index] = action.payload
        }
        console.log('班级更新成功V2:', action.payload)
      })
      .addCase(updateClassV2.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 删除班级
      .addCase(deleteClassV2.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(deleteClassV2.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items = state.classes.items.filter(item => item.id !== action.payload)
        state.classes.total -= 1
        console.log('班级删除成功V2:', action.payload)
      })
      .addCase(deleteClassV2.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
  }
})

export const {
  setSelectedStudent,
  setSelectedClass,
  clearStudentsError,
  clearClassesError,
  resetStudents,
  resetClasses
} = dataSliceV2.actions

export default dataSliceV2.reducer