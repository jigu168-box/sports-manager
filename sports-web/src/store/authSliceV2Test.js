// 简化版authSliceV2用于测试
import { createSlice } from '@reduxjs/toolkit'

const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  loading: false,
  error: null,
  apiVersion: 'v2'
}

const authSliceV2Test = createSlice({
  name: 'authV2',
  initialState,
  reducers: {
    setAuthenticated: (state, action) => {
      state.isAuthenticated = action.payload.isAuthenticated
      state.user = action.payload.user
      state.token = action.payload.token
    },
    clearAuth: (state) => {
      state.isAuthenticated = false
      state.user = null
      state.token = null
    }
  }
})

export const { setAuthenticated, clearAuth } = authSliceV2Test.actions
export default authSliceV2Test.reducer