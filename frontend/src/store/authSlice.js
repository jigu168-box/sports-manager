// 认证状态管理
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

// API 基础配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8002'

console.log('API_BASE_URL:', API_BASE_URL) // 调试信息

// 配置 axios
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  },
  timeout: 60000 // 60秒超时，用于批量操作
})

// 请求拦截器 - 添加认证令牌
api.interceptors.request.use(
  (config) => {
    console.log('API请求:', config.method?.toUpperCase(), config.url, config.data) // 调试信息
    try {
      const token = localStorage.getItem('access_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    } catch (error) {
      console.warn('无法访问localStorage:', error)
    }
    return config
  },
  (error) => {
    console.error('请求拦截器错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理认证错误
api.interceptors.response.use(
  (response) => {
    console.log('API响应:', response.status, response.data) // 调试信息
    return response
  },
  (error) => {
    console.error('API响应错误:', error.response?.status, error.response?.data, error.message)
    
    if (error.response?.status === 401) {
      // 令牌过期或无效，清除本地存储并跳转到登录页
      try {
        localStorage.removeItem('access_token')
        localStorage.removeItem('user_info')
      } catch (e) {
        console.warn('无法清除localStorage:', e)
      }
      
      // 只在浏览器环境中跳转
      if (typeof window !== 'undefined') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// 异步 thunks
export const loginUser = createAsyncThunk(
  'auth/login',
  async ({ username, password }, { rejectWithValue }) => {
    try {
      console.log('开始登录请求:', { username })
      const response = await api.post('/api/v1/auth/login', {
        username,
        password
      })
      
      const { access_token, user_info } = response.data
      
      // 安全地存储到本地存储
      try {
        if (typeof window !== 'undefined') {
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('user_info', JSON.stringify(user_info))
        }
      } catch (error) {
        console.warn('无法保存到localStorage:', error)
      }
      
      return response.data
    } catch (error) {
      console.error('登录失败:', error)
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '登录失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const registerUser = createAsyncThunk(
  'auth/register',
  async (userData, { rejectWithValue }) => {
    try {
      console.log('开始注册请求:', userData)
      const response = await api.post('/api/v1/auth/register', userData)
      console.log('注册成功:', response.data)
      return response.data
    } catch (error) {
      console.error('注册失败:', error)
      
      // 详细的错误处理
      let errorMessage = '注册失败'
      
      if (error.response) {
        // 服务器响应了错误状态码
        const { status, data } = error.response
        console.error('服务器错误:', status, data)
        
        if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else if (typeof data === 'string') {
          errorMessage = data
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        // 请求已发出但没有收到响应
        console.error('网络错误:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        // 其他错误
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const getCurrentUser = createAsyncThunk(
  'auth/getCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.get('/api/v1/auth/me')
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '获取用户信息失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const updateUserProfile = createAsyncThunk(
  'auth/updateProfile',
  async (userData, { rejectWithValue }) => {
    try {
      const response = await api.put('/api/v1/auth/me', userData)
      return response.data
    } catch (error) {
      console.error('更新用户信息失败:', error)
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '更新用户信息失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const changePassword = createAsyncThunk(
  'auth/changePassword',
  async ({ currentPassword, newPassword }, { rejectWithValue }) => {
    try {
      const response = await api.put('/api/v1/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword
      })
      return response.data
    } catch (error) {
      console.error('修改密码失败:', error)
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '修改密码失败'
      return rejectWithValue(errorMessage)
    }
  }
)

// 初始状态
const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  loading: false,
  error: null
}

// 创建 slice
const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    logout: (state) => {
      state.isAuthenticated = false
      state.user = null
      state.token = null
      state.error = null
      
      // 安全地清除本地存储
      try {
        if (typeof window !== 'undefined') {
          localStorage.removeItem('access_token')
          localStorage.removeItem('user_info')
        }
      } catch (error) {
        console.warn('无法清除localStorage:', error)
      }
    },
    clearError: (state) => {
      state.error = null
    },
    initializeAuth: (state) => {
      // 安全地从本地存储恢复认证状态
      try {
        if (typeof window !== 'undefined') {
          const token = localStorage.getItem('access_token')
          const userInfo = localStorage.getItem('user_info')
          
          if (token && userInfo) {
            state.isAuthenticated = true
            state.token = token
            state.user = JSON.parse(userInfo)
            console.log('从localStorage恢复认证状态:', state.user)
          }
        }
      } catch (error) {
        console.warn('无法从localStorage恢复状态:', error)
        // 如果出错，确保状态是清空的
        state.isAuthenticated = false
        state.token = null
        state.user = null
      }
    }
  },
  extraReducers: (builder) => {
    builder
      // 登录
      .addCase(loginUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.loading = false
        state.isAuthenticated = true
        state.token = action.payload.access_token
        state.user = action.payload.user_info
        state.error = null
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.loading = false
        state.isAuthenticated = false
        state.token = null
        state.user = null
        state.error = action.payload
      })
      
      // 注册
      .addCase(registerUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(registerUser.fulfilled, (state) => {
        state.loading = false
        state.error = null
      })
      .addCase(registerUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      
      // 获取当前用户
      .addCase(getCurrentUser.pending, (state) => {
        state.loading = true
      })
      .addCase(getCurrentUser.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload
        // 安全地更新本地存储
        try {
          if (typeof window !== 'undefined') {
            localStorage.setItem('user_info', JSON.stringify(action.payload))
          }
        } catch (error) {
          console.warn('无法更新localStorage:', error)
        }
      })
      .addCase(getCurrentUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      
      // 更新用户信息
      .addCase(updateUserProfile.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(updateUserProfile.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload
        // 安全地更新本地存储
        try {
          if (typeof window !== 'undefined') {
            localStorage.setItem('user_info', JSON.stringify(action.payload))
          }
        } catch (error) {
          console.warn('无法更新localStorage:', error)
        }
      })
      .addCase(updateUserProfile.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      
      // 修改密码
      .addCase(changePassword.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(changePassword.fulfilled, (state) => {
        state.loading = false
      })
      .addCase(changePassword.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
  }
})

export const { logout, clearError, initializeAuth } = authSlice.actions

export default authSlice.reducer

// 导出 API 实例供其他模块使用
export { api }