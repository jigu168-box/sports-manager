// 数据管理 - 学生和班级数据
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { academicService, adminService } from '../services'

// 异步thunks - 学生管理
export const fetchStudents = createAsyncThunk(
  'data/fetchStudents',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('获取学生列表:', params)
      const response = await academicService.students.getList(params)
      return response
    } catch (error) {
      console.error('获取学生列表失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const createStudent = createAsyncThunk(
  'data/createStudent',
  async (studentData, { rejectWithValue }) => {
    try {
      console.log('创建学生:', studentData)
      const response = await academicService.students.create(studentData)
      return response
    } catch (error) {
      console.error('创建学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateStudent = createAsyncThunk(
  'data/updateStudent',
  async ({ studentId, studentData }, { rejectWithValue }) => {
    try {
      console.log('更新学生:', studentId, studentData)
      const response = await academicService.students.update(studentId, studentData)
      return response
    } catch (error) {
      console.error('更新学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteStudent = createAsyncThunk(
  'data/deleteStudent',
  async (studentId, { rejectWithValue }) => {
    try {
      console.log('删除学生:', studentId)
      await academicService.students.delete(studentId)
      return studentId
    } catch (error) {
      console.error('删除学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteAllStudents = createAsyncThunk(
  'data/deleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('清空所有学生')
      const response = await academicService.students.deleteAll()
      return response
    } catch (error) {
      console.error('清空学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const permanentlyDeleteAllStudents = createAsyncThunk(
  'data/permanentlyDeleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('永久删除所有学生')
      const response = await academicService.students.permanentDeleteAll()
      return response
    } catch (error) {
      console.error('永久删除学生失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 异步thunks - 班级管理
export const fetchClasses = createAsyncThunk(
  'data/fetchClasses',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('获取班级列表:', params)
      const response = await academicService.classes.getList(params)
      return response
    } catch (error) {
      console.error('获取班级列表失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const createClass = createAsyncThunk(
  'data/createClass',
  async (classData, { rejectWithValue }) => {
    try {
      console.log('创建班级:', classData)
      const response = await academicService.classes.create(classData)
      return response
    } catch (error) {
      console.error('创建班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateClass = createAsyncThunk(
  'data/updateClass',
  async ({ classId, classData }, { rejectWithValue }) => {
    try {
      console.log('更新班级:', classId, classData)
      const response = await academicService.classes.update(classId, classData)
      return response
    } catch (error) {
      console.error('更新班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteClass = createAsyncThunk(
  'data/deleteClass',
  async (classId, { rejectWithValue }) => {
    try {
      console.log('删除班级:', classId)
      await academicService.classes.delete(classId)
      return classId
    } catch (error) {
      console.error('删除班级失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 异步thunks - 学校信息管理
export const fetchSchoolInfo = createAsyncThunk(
  'data/fetchSchoolInfo',
  async (_, { rejectWithValue }) => {
    try {
      console.log('获取学校信息')
      const response = await adminService.school.getInfo()
      return response
    } catch (error) {
      console.error('获取学校信息失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateSchoolInfo = createAsyncThunk(
  'data/updateSchoolInfo',
  async (schoolData, { rejectWithValue }) => {
    try {
      console.log('更新学校信息:', schoolData)
      const response = await adminService.school.updateInfo(schoolData)
      return response
    } catch (error) {
      console.error('更新学校信息失败:', error)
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
  
  // 学校信息
  schoolInfo: {
    schoolName: '',
    schoolLevel: '',
    principal: '',
    establishedYear: null,
    phone: '',
    email: '',
    address: '',
    description: '',
    totalStudents: null,
    totalTeachers: null,
    campusArea: '',
    buildingArea: '',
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
const dataSlice = createSlice({
  name: 'data',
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
    },
    
    // 清除学校信息错误
    clearSchoolInfoError: (state) => {
      state.schoolInfo.error = null
    },
    
    // 重置学校信息
    resetSchoolInfo: (state) => {
      state.schoolInfo = initialState.schoolInfo
    }
  },
  extraReducers: (builder) => {
    builder
      // 获取学生列表
      .addCase(fetchStudents.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(fetchStudents.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = action.payload.items || []
        state.students.total = action.payload.total || 0
        state.students.page = action.payload.page || 1
        console.log('学生列表更新成功:', state.students)
      })
      .addCase(fetchStudents.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 创建学生
      .addCase(createStudent.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(createStudent.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items.unshift(action.payload)
        state.students.total += 1
        console.log('学生创建成功:', action.payload)
      })
      .addCase(createStudent.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 更新学生
      .addCase(updateStudent.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(updateStudent.fulfilled, (state, action) => {
        state.students.loading = false
        const index = state.students.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.students.items[index] = action.payload
        }
        console.log('学生更新成功:', action.payload)
      })
      .addCase(updateStudent.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 删除学生
      .addCase(deleteStudent.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(deleteStudent.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = state.students.items.filter(item => item.id !== action.payload)
        state.students.total -= 1
        console.log('学生删除成功:', action.payload)
      })
      .addCase(deleteStudent.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 清空所有学生
      .addCase(deleteAllStudents.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(deleteAllStudents.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = []
        state.students.total = 0
        state.students.page = 1
        console.log('学生清空成功:', action.payload)
      })
      .addCase(deleteAllStudents.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 永久删除所有学生
      .addCase(permanentlyDeleteAllStudents.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(permanentlyDeleteAllStudents.fulfilled, (state, action) => {
        state.students.loading = false
        state.students.items = []
        state.students.total = 0
        state.students.page = 1
        console.log('学生永久删除成功:', action.payload)
      })
      .addCase(permanentlyDeleteAllStudents.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 获取班级列表
      .addCase(fetchClasses.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(fetchClasses.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items = action.payload.items || []
        state.classes.total = action.payload.total || 0
        state.classes.page = action.payload.page || 1
        console.log('班级列表更新成功:', state.classes)
      })
      .addCase(fetchClasses.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 创建班级
      .addCase(createClass.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(createClass.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items.unshift(action.payload)
        state.classes.total += 1
        console.log('班级创建成功:', action.payload)
      })
      .addCase(createClass.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 更新班级
      .addCase(updateClass.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(updateClass.fulfilled, (state, action) => {
        state.classes.loading = false
        const index = state.classes.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.classes.items[index] = action.payload
        }
        console.log('班级更新成功:', action.payload)
      })
      .addCase(updateClass.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 删除班级
      .addCase(deleteClass.pending, (state) => {
        state.classes.loading = true
        state.classes.error = null
      })
      .addCase(deleteClass.fulfilled, (state, action) => {
        state.classes.loading = false
        state.classes.items = state.classes.items.filter(item => item.id !== action.payload)
        state.classes.total -= 1
        console.log('班级删除成功:', action.payload)
      })
      .addCase(deleteClass.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 获取学校信息
      .addCase(fetchSchoolInfo.pending, (state) => {
        state.schoolInfo.loading = true
        state.schoolInfo.error = null
      })
      .addCase(fetchSchoolInfo.fulfilled, (state, action) => {
        state.schoolInfo.loading = false
        Object.assign(state.schoolInfo, action.payload)
        console.log('学校信息更新成功:', state.schoolInfo)
      })
      .addCase(fetchSchoolInfo.rejected, (state, action) => {
        state.schoolInfo.loading = false
        state.schoolInfo.error = action.payload
      })
      
      // 更新学校信息
      .addCase(updateSchoolInfo.pending, (state) => {
        state.schoolInfo.loading = true
        state.schoolInfo.error = null
      })
      .addCase(updateSchoolInfo.fulfilled, (state, action) => {
        state.schoolInfo.loading = false
        Object.assign(state.schoolInfo, action.payload)
        console.log('学校信息更新成功:', action.payload)
      })
      .addCase(updateSchoolInfo.rejected, (state, action) => {
        state.schoolInfo.loading = false
        state.schoolInfo.error = action.payload
      })
  }
})

export const {
  setSelectedStudent,
  setSelectedClass,
  clearStudentsError,
  clearClassesError,
  resetStudents,
  resetClasses,
  clearSchoolInfoError,
  resetSchoolInfo
} = dataSlice.actions

export default dataSlice.reducer