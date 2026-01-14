// 认证状态管理
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { authService } from '../services'

// 异步 thunks - 使用V2 API
export const loginUser = createAsyncThunk(
  'authV2/login',
  async ({ username, password }, { rejectWithValue }) => {
    try {
      console.log('开始V2登录请求:', { username })
      const response = await authService.login(username, password)
      
      const { access_token, user_info } = response
      
      // 安全地存储到本地存储
      try {
        if (typeof window !== 'undefined') {
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('user_info', JSON.stringify(user_info))
        }
      } catch (error) {
        console.warn('无法保存到localStorage:', error)
      }
      
      return response
    } catch (error) {
      console.error('V2登录失败:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '登录失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const registerUser = createAsyncThunk(
  'authV2/register',
  async (userData, { rejectWithValue }) => {
    try {
      console.log('开始V2注册请求:', userData)
      const response = await authService.register(userData)
      console.log('V2注册成功:', response)
      return response
    } catch (error) {
      console.error('V2注册失败:', error)
      
      let errorMessage = '注册失败'
      
      if (error.response) {
        const { status, data } = error.response
        console.error('服务器错误:', status, data)
        
        if (data?.error) {
          errorMessage = data.error
        } else if (data?.detail) {
          errorMessage = data.detail
        } else if (data?.message) {
          errorMessage = data.message
        } else if (typeof data === 'string') {
          errorMessage = data
        } else {
          errorMessage = `服务器错误 (${status})`
        }
      } else if (error.request) {
        console.error('网络错误:', error.request)
        errorMessage = '网络连接失败，请检查网络设置'
      } else {
        console.error('请求配置错误:', error.message)
        errorMessage = error.message || '请求失败'
      }
      
      return rejectWithValue(errorMessage)
    }
  }
)

export const getCurrentUser = createAsyncThunk(
  'authV2/getCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authService.getCurrentUser()
      return response
    } catch (error) {
      console.error('V2获取用户信息失败:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '获取用户信息失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const updateUserProfile = createAsyncThunk(
  'authV2/updateProfile',
  async (userData, { rejectWithValue }) => {
    try {
      const response = await authService.updateCurrentUser(userData)
      return response
    } catch (error) {
      console.error('V2更新用户信息失败:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '更新用户信息失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const changePassword = createAsyncThunk(
  'authV2/changePassword',
  async ({ currentPassword, newPassword }, { rejectWithValue }) => {
    try {
      const response = await authService.changePassword({
        current_password: currentPassword,
        new_password: newPassword
      })
      return response
    } catch (error) {
      console.error('V2修改密码失败:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '修改密码失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const refreshToken = createAsyncThunk(
  'authV2/refreshToken',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authService.refreshToken()
      
      const { access_token, user_info } = response
      
      // 更新本地存储
      try {
        if (typeof window !== 'undefined') {
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('user_info', JSON.stringify(user_info))
        }
      } catch (error) {
        console.warn('无法更新localStorage:', error)
      }
      
      return response
    } catch (error) {
      console.error('V2刷新令牌失败:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          '刷新令牌失败'
      return rejectWithValue(errorMessage)
    }
  }
)

export const logoutUser = createAsyncThunk(
  'authV2/logout',
  async (_, { rejectWithValue }) => {
    try {
      await authService.logout()
      return true
    } catch (error) {
      console.error('V2登出失败:', error)
      // 即使服务器登出失败，也要清除本地状态
      return true
    }
  }
)

// 初始状态
const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  loading: false,
  error: null,
  apiVersion: 'v2' // 标识当前使用的API版本
}

// 创建 slice
const authSliceV2 = createSlice({
  name: 'authV2',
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
            console.log('从localStorage恢复V2认证状态:', state.user)
          }
        }
      } catch (error) {
        console.warn('无法从localStorage恢复状态:', error)
        // 如果出错，确保状态是清空的
        state.isAuthenticated = false
        state.token = null
        state.user = null
      }
    },
    switchApiVersion: (state, action) => {
      state.apiVersion = action.payload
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
      
      // 刷新令牌
      .addCase(refreshToken.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(refreshToken.fulfilled, (state, action) => {
        state.loading = false
        state.token = action.payload.access_token
        state.user = action.payload.user_info
      })
      .addCase(refreshToken.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      
      // 登出
      .addCase(logoutUser.pending, (state) => {
        state.loading = true
      })
      .addCase(logoutUser.fulfilled, (state) => {
        state.loading = false
        state.isAuthenticated = false
        state.user = null
        state.token = null
        state.error = null
        
        // 清除本地存储
        try {
          if (typeof window !== 'undefined') {
            localStorage.removeItem('access_token')
            localStorage.removeItem('user_info')
          }
        } catch (error) {
          console.warn('无法清除localStorage:', error)
        }
      })
      .addCase(logoutUser.rejected, (state) => {
        state.loading = false
        // 即使登出失败，也要清除本地状态
        state.isAuthenticated = false
        state.user = null
        state.token = null
        
        try {
          if (typeof window !== 'undefined') {
            localStorage.removeItem('access_token')
            localStorage.removeItem('user_info')
          }
        } catch (error) {
          console.warn('无法清除localStorage:', error)
        }
      })
  }
})

export const { logout, clearError, initializeAuth, switchApiVersion } = authSliceV2.actions

export default authSliceV2.reducer