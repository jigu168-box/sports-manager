// 数据状态管理
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { api } from './authSlice'

// 异步 thunks - 学生管理
export const fetchStudents = createAsyncThunk(
  'data/fetchStudents',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      Object.keys(params).forEach(key => {
        if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
          queryParams.append(key, params[key])
        }
      })
      
      const response = await api.get(`/api/v1/students/?${queryParams}`)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '获取学生列表失败'
      )
    }
  }
)

export const createStudent = createAsyncThunk(
  'data/createStudent',
  async (studentData, { rejectWithValue }) => {
    try {
      console.log('发送学生创建请求:', studentData)
      const response = await api.post('/api/v1/students/', studentData)
      console.log('学生创建成功:', response.data)
      return response.data
    } catch (error) {
      console.error('学生创建失败:', error)
      
      let errorMessage = '创建学生失败'
      
      if (error.response) {
        const { status, data } = error.response
        console.error('服务器响应错误:', status, data)
        
        if (status === 422) {
          // 数据验证错误
          if (data.detail && Array.isArray(data.detail)) {
            const validationErrors = data.detail.map(err => `${err.loc?.join('.')}: ${err.msg}`).join('; ')
            errorMessage = `数据验证失败: ${validationErrors}`
          } else if (data.detail) {
            errorMessage = `数据验证失败: ${data.detail}`
          } else {
            errorMessage = '数据格式不正确'
          }
        } else if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        console.error('网络请求失败:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const updateStudent = createAsyncThunk(
  'data/updateStudent',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/api/v1/students/${id}`, data)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '更新学生信息失败'
      )
    }
  }
)

export const deleteStudent = createAsyncThunk(
  'data/deleteStudent',
  async (studentId, { rejectWithValue }) => {
    try {
      await api.delete(`/api/v1/students/${studentId}`)
      return studentId
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '删除学生失败'
      )
    }
  }
)

export const deleteAllStudents = createAsyncThunk(
  'data/deleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('发送清空所有学生请求')
      const response = await api.delete('/api/v1/students/')
      console.log('清空学生成功:', response.data)
      return response.data
    } catch (error) {
      console.error('清空学生失败:', error)
      
      let errorMessage = '清空学生信息失败'
      
      if (error.response) {
        const { status, data } = error.response
        console.error('服务器响应错误:', status, data)
        
        if (status === 403) {
          errorMessage = '权限不足，只有管理员可以清空学生信息'
        } else if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        console.error('网络请求失败:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const permanentlyDeleteAllStudents = createAsyncThunk(
  'data/permanentlyDeleteAllStudents',
  async (_, { rejectWithValue }) => {
    try {
      console.log('发送永久删除所有学生请求')
      const response = await api.delete('/api/v1/students/permanent')
      console.log('永久删除学生成功:', response.data)
      return response.data
    } catch (error) {
      console.error('永久删除学生失败:', error)
      
      let errorMessage = '永久删除学生信息失败'
      
      if (error.response) {
        const { status, data } = error.response
        console.error('服务器响应错误:', status, data)
        
        if (status === 403) {
          errorMessage = '权限不足，只有管理员可以永久删除学生信息'
        } else if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        console.error('网络请求失败:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const batchImportStudents = createAsyncThunk(
  'data/batchImportStudents',
  async ({ students, mode, auto_create_classes = true }, { rejectWithValue }) => {
    try {
      console.log('发送批量导入学生请求:', { students: students.length, mode, auto_create_classes })
      const response = await api.post('/api/v1/students/batch-import', {
        students,
        mode,
        auto_create_classes
      })
      console.log('批量导入学生成功:', response.data)
      return response.data
    } catch (error) {
      console.error('批量导入学生失败:', error)
      
      let errorMessage = '批量导入学生失败'
      
      if (error.response) {
        const { status, data } = error.response
        console.error('服务器响应错误:', status, data)
        
        if (status === 422) {
          // 数据验证错误
          if (data.detail && Array.isArray(data.detail)) {
            const validationErrors = data.detail.map(err => `${err.loc?.join('.')}: ${err.msg}`).join('; ')
            errorMessage = `数据验证失败: ${validationErrors}`
          } else if (data.detail) {
            errorMessage = `数据验证失败: ${data.detail}`
          } else {
            errorMessage = '数据格式不正确'
          }
        } else if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        console.error('网络请求失败:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

// 异步 thunks - 用户管理
export const fetchUsers = createAsyncThunk(
  'data/fetchUsers',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      Object.keys(params).forEach(key => {
        if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
          queryParams.append(key, params[key])
        }
      })
      
      const response = await api.get(`/api/v1/auth/users?${queryParams}`)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '获取用户列表失败'
      )
    }
  }
)

export const createUser = createAsyncThunk(
  'data/createUser',
  async (userData, { rejectWithValue }) => {
    try {
      const response = await api.post('/api/v1/users/', userData)
      return response.data
    } catch (error) {
      let errorMessage = '创建用户失败'
      
      if (error.response) {
        const { status, data } = error.response
        
        if (status === 422) {
          if (data.detail && Array.isArray(data.detail)) {
            const validationErrors = data.detail.map(err => `${err.loc?.join('.')}: ${err.msg}`).join('; ')
            errorMessage = `数据验证失败: ${validationErrors}`
          } else if (data.detail) {
            errorMessage = `数据验证失败: ${data.detail}`
          }
        } else if (data?.detail) {
          errorMessage = data.detail
        }
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const updateUser = createAsyncThunk(
  'data/updateUser',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/api/v1/users/${id}`, data)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '更新用户信息失败'
      )
    }
  }
)

export const deleteUser = createAsyncThunk(
  'data/deleteUser',
  async (userId, { rejectWithValue }) => {
    try {
      await api.delete(`/api/v1/users/${userId}`)
      return userId
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '删除用户失败'
      )
    }
  }
)

export const resetUserPassword = createAsyncThunk(
  'data/resetUserPassword',
  async ({ userId, passwordData }, { rejectWithValue }) => {
    try {
      const response = await api.post(`/api/v1/users/${userId}/reset-password`, passwordData)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '重置密码失败'
      )
    }
  }
)

export const toggleUserStatus = createAsyncThunk(
  'data/toggleUserStatus',
  async ({ userId, status }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/api/v1/users/${userId}/toggle-status`, { status })
      return { userId, status, message: response.data.message }
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '切换用户状态失败'
      )
    }
  }
)

// 异步 thunks - 班级管理
export const fetchClasses = createAsyncThunk(
  'data/fetchClasses',
  async (params = {}, { rejectWithValue }) => {
    try {
      const queryParams = new URLSearchParams()
      Object.keys(params).forEach(key => {
        if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
          queryParams.append(key, params[key])
        }
      })
      
      const response = await api.get(`/api/v1/classes/?${queryParams}`)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '获取班级列表失败'
      )
    }
  }
)

export const createClass = createAsyncThunk(
  'data/createClass',
  async (classData, { rejectWithValue }) => {
    try {
      const response = await api.post('/api/v1/classes/', classData)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '创建班级失败'
      )
    }
  }
)

export const updateClass = createAsyncThunk(
  'data/updateClass',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/api/v1/classes/${id}`, data)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '更新班级信息失败'
      )
    }
  }
)

export const deleteClass = createAsyncThunk(
  'data/deleteClass',
  async (classId, { rejectWithValue }) => {
    try {
      await api.delete(`/api/v1/classes/${classId}`)
      return classId
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '删除班级失败'
      )
    }
  }
)

// 异步 thunks - 学校信息管理
export const fetchSchoolInfo = createAsyncThunk(
  'data/fetchSchoolInfo',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.get('/api/v1/school/info')
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '获取学校信息失败'
      )
    }
  }
)

export const updateSchoolInfo = createAsyncThunk(
  'data/updateSchoolInfo',
  async (schoolData, { rejectWithValue }) => {
    try {
      const response = await api.put('/api/v1/school/info', schoolData)
      return response.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || '更新学校信息失败'
      )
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
    totalPages: 0,
    loading: false,
    error: null
  },
  
  // 班级数据
  classes: {
    items: [],
    total: 0,
    loading: false,
    error: null
  },
  
  // 用户数据
  users: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 10,
    totalPages: 0,
    loading: false,
    error: null
  },
  
  // 学校信息
  schoolInfo: {
    schoolName: '体育教学辅助系统',
    schoolLevel: 'primary',
    address: '',
    phone: '',
    principal: '',
    foundedYear: new Date().getFullYear(),
    loading: false,
    error: null
  },
  
  // 全局加载状态
  loading: false,
  error: null
}

// 创建 slice
const dataSlice = createSlice({
  name: 'data',
  initialState,
  reducers: {
    // 设置加载状态
    setLoading: (state, action) => {
      state.loading = action.payload
    },
    
    // 设置错误信息
    setError: (state, action) => {
      state.error = action.payload
    },
    
    // 清除错误信息
    clearError: (state) => {
      state.error = null
    },
    
    // 重置学生数据
    resetStudents: (state) => {
      state.students = initialState.students
    },
    
    // 重置班级数据
    resetClasses: (state) => {
      state.classes = initialState.classes
    },
    
    // 重置用户数据
    resetUsers: (state) => {
      state.users = initialState.users
    },
    
    // 设置学校信息
    setSchoolInfo: (state, action) => {
      state.schoolInfo = { ...state.schoolInfo, ...action.payload }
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
        state.students.pageSize = action.payload.page_size || 10
        state.students.totalPages = action.payload.total_pages || 1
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
        state.students.items.push(action.payload)
        state.students.total += 1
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
        state.students.totalPages = 1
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
        state.students.totalPages = 1
      })
      .addCase(permanentlyDeleteAllStudents.rejected, (state, action) => {
        state.students.loading = false
        state.students.error = action.payload
      })
      
      // 批量导入学生
      .addCase(batchImportStudents.pending, (state) => {
        state.students.loading = true
        state.students.error = null
      })
      .addCase(batchImportStudents.fulfilled, (state, action) => {
        state.students.loading = false
        // 导入成功后需要重新获取学生列表
      })
      .addCase(batchImportStudents.rejected, (state, action) => {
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
        state.classes.items.push(action.payload)
        state.classes.total += 1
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
      })
      .addCase(deleteClass.rejected, (state, action) => {
        state.classes.loading = false
        state.classes.error = action.payload
      })
      
      // 获取用户列表
      .addCase(fetchUsers.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(fetchUsers.fulfilled, (state, action) => {
        state.users.loading = false
        state.users.items = action.payload.items || []
        state.users.total = action.payload.total || 0
        state.users.page = action.payload.page || 1
        state.users.pageSize = action.payload.page_size || 10
        state.users.totalPages = action.payload.total_pages || 1
      })
      .addCase(fetchUsers.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 创建用户
      .addCase(createUser.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(createUser.fulfilled, (state, action) => {
        state.users.loading = false
        if (action.payload.user) {
          state.users.items.push(action.payload.user)
          state.users.total += 1
        }
      })
      .addCase(createUser.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 更新用户
      .addCase(updateUser.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(updateUser.fulfilled, (state, action) => {
        state.users.loading = false
        if (action.payload.user) {
          const index = state.users.items.findIndex(item => item.id === action.payload.user.id)
          if (index !== -1) {
            state.users.items[index] = action.payload.user
          }
        }
      })
      .addCase(updateUser.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 删除用户
      .addCase(deleteUser.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(deleteUser.fulfilled, (state, action) => {
        state.users.loading = false
        state.users.items = state.users.items.filter(item => item.id !== action.payload)
        state.users.total -= 1
      })
      .addCase(deleteUser.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 重置密码
      .addCase(resetUserPassword.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(resetUserPassword.fulfilled, (state, action) => {
        state.users.loading = false
        // 密码重置成功，不需要更新状态
      })
      .addCase(resetUserPassword.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 切换用户状态
      .addCase(toggleUserStatus.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(toggleUserStatus.fulfilled, (state, action) => {
        state.users.loading = false
        const { userId, status } = action.payload
        const index = state.users.items.findIndex(item => item.id === userId)
        if (index !== -1) {
          state.users.items[index].status = status
        }
      })
      .addCase(toggleUserStatus.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 获取学校信息
      .addCase(fetchSchoolInfo.pending, (state) => {
        state.schoolInfo.loading = true
        state.schoolInfo.error = null
      })
      .addCase(fetchSchoolInfo.fulfilled, (state, action) => {
        state.schoolInfo.loading = false
        state.schoolInfo = { ...state.schoolInfo, ...action.payload }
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
        if (action.payload.data) {
          state.schoolInfo = { ...state.schoolInfo, ...action.payload.data }
        }
      })
      .addCase(updateSchoolInfo.rejected, (state, action) => {
        state.schoolInfo.loading = false
        state.schoolInfo.error = action.payload
      })
  }
})

// 导出 actions
export const {
  setLoading,
  setError,
  clearError,
  resetStudents,
  resetClasses,
  resetUsers,
  setSchoolInfo
} = dataSlice.actions

// 导出 reducer
export default dataSlice.reducer