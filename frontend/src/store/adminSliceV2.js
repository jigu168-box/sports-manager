// 管理员功能V2版本 - 用户管理和系统管理
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { adminV2Service } from '../services'

// 异步thunks - 用户管理
export const fetchUsersV2 = createAsyncThunk(
  'adminV2/fetchUsers',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('获取用户列表V2:', params)
      const response = await adminV2Service.users.getList(params)
      return response
    } catch (error) {
      console.error('获取用户列表失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const createUserV2 = createAsyncThunk(
  'adminV2/createUser',
  async (userData, { rejectWithValue }) => {
    try {
      console.log('创建用户V2:', userData)
      const response = await adminV2Service.users.create(userData)
      return response
    } catch (error) {
      console.error('创建用户失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateUserV2 = createAsyncThunk(
  'adminV2/updateUser',
  async ({ userId, userData }, { rejectWithValue }) => {
    try {
      console.log('更新用户V2:', userId, userData)
      const response = await adminV2Service.users.update(userId, userData)
      return response
    } catch (error) {
      console.error('更新用户失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const deleteUserV2 = createAsyncThunk(
  'adminV2/deleteUser',
  async (userId, { rejectWithValue }) => {
    try {
      console.log('删除用户V2:', userId)
      await adminV2Service.users.delete(userId)
      return userId
    } catch (error) {
      console.error('删除用户失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const updateUserRoleV2 = createAsyncThunk(
  'adminV2/updateUserRole',
  async ({ userId, role }, { rejectWithValue }) => {
    try {
      console.log('更新用户角色V2:', userId, role)
      const response = await adminV2Service.users.updateRole(userId, role)
      return response
    } catch (error) {
      console.error('更新用户角色失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const toggleUserStatusV2 = createAsyncThunk(
  'adminV2/toggleUserStatus',
  async ({ userId, status }, { rejectWithValue }) => {
    try {
      console.log('切换用户状态V2:', userId, status)
      const response = await adminV2Service.users.toggleStatus(userId, status)
      return response
    } catch (error) {
      console.error('切换用户状态失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 异步thunks - 系统管理
export const fetchSystemInfoV2 = createAsyncThunk(
  'adminV2/fetchSystemInfo',
  async (_, { rejectWithValue }) => {
    try {
      console.log('获取系统信息V2')
      const response = await adminV2Service.system.getInfo()
      return response
    } catch (error) {
      console.error('获取系统信息失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const systemHealthCheckV2 = createAsyncThunk(
  'adminV2/systemHealthCheck',
  async (_, { rejectWithValue }) => {
    try {
      console.log('系统健康检查V2')
      const response = await adminV2Service.system.healthCheck()
      return response
    } catch (error) {
      console.error('系统健康检查失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

export const fetchSystemStatisticsV2 = createAsyncThunk(
  'adminV2/fetchSystemStatistics',
  async (_, { rejectWithValue }) => {
    try {
      console.log('获取系统统计V2')
      const response = await adminV2Service.system.getStatistics()
      return response
    } catch (error) {
      console.error('获取系统统计失败:', error)
      return rejectWithValue(error.response?.data?.error || error.message)
    }
  }
)

// 初始状态
const initialState = {
  // 用户管理
  users: {
    items: [],
    total: 0,
    page: 1,
    pageSize: 10,
    loading: false,
    error: null
  },
  
  // 系统信息
  systemInfo: {
    data: null,
    loading: false,
    error: null
  },
  
  // 系统健康状态
  healthStatus: {
    data: null,
    loading: false,
    error: null
  },
  
  // 系统统计
  statistics: {
    data: null,
    loading: false,
    error: null
  },
  
  // 当前选中的用户
  selectedUser: null,
  
  // API版本标识
  apiVersion: 'v2'
}

// 创建slice
const adminSliceV2 = createSlice({
  name: 'adminV2',
  initialState,
  reducers: {
    // 设置选中的用户
    setSelectedUser: (state, action) => {
      state.selectedUser = action.payload
    },
    
    // 清除用户错误
    clearUsersError: (state) => {
      state.users.error = null
    },
    
    // 清除系统信息错误
    clearSystemError: (state) => {
      state.systemInfo.error = null
      state.healthStatus.error = null
      state.statistics.error = null
    },
    
    // 重置用户数据
    resetUsers: (state) => {
      state.users = initialState.users
    },
    
    // 重置系统数据
    resetSystemData: (state) => {
      state.systemInfo = initialState.systemInfo
      state.healthStatus = initialState.healthStatus
      state.statistics = initialState.statistics
    }
  },
  extraReducers: (builder) => {
    builder
      // 获取用户列表
      .addCase(fetchUsersV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(fetchUsersV2.fulfilled, (state, action) => {
        state.users.loading = false
        state.users.items = action.payload.items || []
        state.users.total = action.payload.total || 0
        state.users.page = action.payload.page || 1
        console.log('用户列表更新成功V2:', state.users)
      })
      .addCase(fetchUsersV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 创建用户
      .addCase(createUserV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(createUserV2.fulfilled, (state, action) => {
        state.users.loading = false
        state.users.items.unshift(action.payload)
        state.users.total += 1
        console.log('用户创建成功V2:', action.payload)
      })
      .addCase(createUserV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 更新用户
      .addCase(updateUserV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(updateUserV2.fulfilled, (state, action) => {
        state.users.loading = false
        const index = state.users.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.users.items[index] = action.payload
        }
        console.log('用户更新成功V2:', action.payload)
      })
      .addCase(updateUserV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 删除用户
      .addCase(deleteUserV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(deleteUserV2.fulfilled, (state, action) => {
        state.users.loading = false
        state.users.items = state.users.items.filter(item => item.id !== action.payload)
        state.users.total -= 1
        console.log('用户删除成功V2:', action.payload)
      })
      .addCase(deleteUserV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 更新用户角色
      .addCase(updateUserRoleV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(updateUserRoleV2.fulfilled, (state, action) => {
        state.users.loading = false
        const index = state.users.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.users.items[index] = action.payload
        }
        console.log('用户角色更新成功V2:', action.payload)
      })
      .addCase(updateUserRoleV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 切换用户状态
      .addCase(toggleUserStatusV2.pending, (state) => {
        state.users.loading = true
        state.users.error = null
      })
      .addCase(toggleUserStatusV2.fulfilled, (state, action) => {
        state.users.loading = false
        const index = state.users.items.findIndex(item => item.id === action.payload.id)
        if (index !== -1) {
          state.users.items[index] = action.payload
        }
        console.log('用户状态切换成功V2:', action.payload)
      })
      .addCase(toggleUserStatusV2.rejected, (state, action) => {
        state.users.loading = false
        state.users.error = action.payload
      })
      
      // 获取系统信息
      .addCase(fetchSystemInfoV2.pending, (state) => {
        state.systemInfo.loading = true
        state.systemInfo.error = null
      })
      .addCase(fetchSystemInfoV2.fulfilled, (state, action) => {
        state.systemInfo.loading = false
        state.systemInfo.data = action.payload
        console.log('系统信息获取成功V2:', action.payload)
      })
      .addCase(fetchSystemInfoV2.rejected, (state, action) => {
        state.systemInfo.loading = false
        state.systemInfo.error = action.payload
      })
      
      // 系统健康检查
      .addCase(systemHealthCheckV2.pending, (state) => {
        state.healthStatus.loading = true
        state.healthStatus.error = null
      })
      .addCase(systemHealthCheckV2.fulfilled, (state, action) => {
        state.healthStatus.loading = false
        state.healthStatus.data = action.payload
        console.log('系统健康检查成功V2:', action.payload)
      })
      .addCase(systemHealthCheckV2.rejected, (state, action) => {
        state.healthStatus.loading = false
        state.healthStatus.error = action.payload
      })
      
      // 获取系统统计
      .addCase(fetchSystemStatisticsV2.pending, (state) => {
        state.statistics.loading = true
        state.statistics.error = null
      })
      .addCase(fetchSystemStatisticsV2.fulfilled, (state, action) => {
        state.statistics.loading = false
        state.statistics.data = action.payload
        console.log('系统统计获取成功V2:', action.payload)
      })
      .addCase(fetchSystemStatisticsV2.rejected, (state, action) => {
        state.statistics.loading = false
        state.statistics.error = action.payload
      })
  }
})

export const {
  setSelectedUser,
  clearUsersError,
  clearSystemError,
  resetUsers,
  resetSystemData
} = adminSliceV2.actions

export default adminSliceV2.reducer