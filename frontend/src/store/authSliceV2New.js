// 全新的V2认证状态管理
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { authV2Service } from '../services'

// 异步登录thunk
export const loginUserV2 = createAsyncThunk(
  'authV2/login',
  async ({ username, password }, { rejectWithValue }) => {
    try {
      console.log('开始V2登录请求:', { username })
      const response = await authV2Service.login(username, password)
      
      const { access_token, user_info } = response
      
      // 存储到本地存储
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

// 初始状态
const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  loading: false,
  error: null,
  apiVersion: 'v2'
}

// 创建slice
const authSliceV2 = createSlice({
  name: 'authV2',
  initialState,
  reducers: {
    logout: (state) => {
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
    },
    clearError: (state) => {
      state.error = null
    },
    initializeAuth: (state) => {
      // 从本地存储恢复认证状态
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
        state.isAuthenticated = false
        state.token = null
        state.user = null
      }
    }
  },
  extraReducers: (builder) => {
    builder
      // 登录
      .addCase(loginUserV2.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(loginUserV2.fulfilled, (state, action) => {
        state.loading = false
        state.isAuthenticated = true
        state.token = action.payload.access_token
        state.user = action.payload.user_info
        state.error = null
        console.log('V2登录成功，更新Redux状态:', {
          isAuthenticated: state.isAuthenticated,
          user: state.user,
          token: state.token ? state.token.substring(0, 20) + '...' : null
        })
      })
      .addCase(loginUserV2.rejected, (state, action) => {
        state.loading = false
        state.isAuthenticated = false
        state.token = null
        state.user = null
        state.error = action.payload
      })
  }
})

export const { logout, clearError, initializeAuth } = authSliceV2.actions

export default authSliceV2.reducer