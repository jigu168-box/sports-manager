// API 服务配置
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8002'

// 创建 axios 实例
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加认证令牌
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理认证错误
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // 令牌过期或无效，清除本地存储并跳转到登录页
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_info')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 用户认证API
export const authAPI = {
  // 用户登录
  login: async (username, password) => {
    const response = await api.post('/api/v1/auth/login', {
      username,
      password
    })
    return response.data
  },

  // 用户注册
  register: async (userData) => {
    const response = await api.post('/api/v1/auth/register', userData)
    return response.data
  },

  // 获取当前用户信息
  getCurrentUser: async () => {
    const response = await api.get('/api/v1/auth/me')
    return response.data
  },

  // 刷新令牌
  refreshToken: async () => {
    const response = await api.post('/api/v1/auth/refresh')
    return response.data
  },

  // 修改密码
  changePassword: async (passwordData) => {
    const response = await api.put('/api/v1/auth/change-password', passwordData)
    return response.data
  }
}

// 用户管理API
export const userAPI = {
  // 获取用户列表
  getUsers: async (params = {}) => {
    const response = await api.get('/api/v1/auth/users', { params })
    return response.data
  },

  // 获取用户详情
  getUser: async (userId) => {
    const response = await api.get(`/api/v1/users/${userId}`)
    return response.data
  },

  // 创建用户
  createUser: async (userData) => {
    const response = await api.post('/api/v1/users/', userData)
    return response.data
  },

  // 更新用户
  updateUser: async (userId, userData) => {
    const response = await api.put(`/api/v1/users/${userId}`, userData)
    return response.data
  },

  // 删除用户
  deleteUser: async (userId) => {
    const response = await api.delete(`/api/v1/users/${userId}`)
    return response.data
  },

  // 重置密码
  resetPassword: async (userId, passwordData = null) => {
    const response = await api.post(`/api/v1/users/${userId}/reset-password`, passwordData)
    return response.data
  },

  // 切换用户状态
  toggleStatus: async (userId, status) => {
    const response = await api.put(`/api/v1/users/${userId}/toggle-status`, { status })
    return response.data
  }
}

// 班级管理API
export const classAPI = {
  // 获取班级列表
  getClasses: async (params = {}) => {
    const response = await api.get('/api/v1/classes', { params })
    return response.data
  },

  // 根据ID获取班级
  getClass: async (classId) => {
    const response = await api.get(`/api/v1/classes/${classId}`)
    return response.data
  },

  // 根据编码获取班级
  getClassByCode: async (classCode) => {
    const response = await api.get(`/api/v1/classes/code/${classCode}`)
    return response.data
  },

  // 创建班级
  createClass: async (classData) => {
    const response = await api.post('/api/v1/classes', classData)
    return response.data
  },

  // 更新班级
  updateClass: async (classId, classData) => {
    const response = await api.put(`/api/v1/classes/${classId}`, classData)
    return response.data
  },

  // 删除班级
  deleteClass: async (classId) => {
    const response = await api.delete(`/api/v1/classes/${classId}`)
    return response.data
  },

  // 班级编码相关API
  
  // 生成班级编码
  generateClassCode: async (gradeCode, campusId, classNumber) => {
    const response = await api.get('/api/v1/classes/codes/generate', {
      params: { grade_code: gradeCode, campus_id: campusId, class_number: classNumber }
    })
    return response.data
  },

  // 解析班级编码
  parseClassCode: async (classCode) => {
    const response = await api.get(`/api/v1/classes/codes/parse/${classCode}`)
    return response.data
  },

  // 验证班级编码
  validateClassCode: async (classCode) => {
    const response = await api.get(`/api/v1/classes/codes/validate/${classCode}`)
    return response.data
  },

  // 搜索班级编码
  searchClassCodes: async (keyword, limit = 20) => {
    const response = await api.get('/api/v1/classes/codes/search', {
      params: { keyword, limit }
    })
    return response.data
  },

  // 获取班级编码统计
  getClassCodeStatistics: async () => {
    const response = await api.get('/api/v1/classes/codes/statistics')
    return response.data
  }
}

// 学生管理API
export const studentAPI = {
  // 获取学生列表
  getStudents: async (params = {}) => {
    const response = await api.get('/api/v1/students', { params })
    return response.data
  },

  // 根据ID获取学生
  getStudent: async (studentId) => {
    const response = await api.get(`/api/v1/students/${studentId}`)
    return response.data
  },

  // 创建学生
  createStudent: async (studentData) => {
    const response = await api.post('/api/v1/students', studentData)
    return response.data
  },

  // 更新学生
  updateStudent: async (studentId, studentData) => {
    const response = await api.put(`/api/v1/students/${studentId}`, studentData)
    return response.data
  },

  // 删除学生
  deleteStudent: async (studentId) => {
    const response = await api.delete(`/api/v1/students/${studentId}`)
    return response.data
  },

  // 批量导入学生
  importStudents: async (fileData) => {
    const formData = new FormData()
    formData.append('file', fileData)
    const response = await api.post('/api/v1/students/import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  },

  // 导出学生数据
  exportStudents: async (params = {}) => {
    const response = await api.get('/api/v1/students/export', {
      params,
      responseType: 'blob'
    })
    return response.data
  }
}

// 体测管理API
export const physicalTestAPI = {
  // 获取体测记录列表
  getPhysicalTests: async (params = {}) => {
    const response = await api.get('/api/v1/physical-tests', { params })
    return response.data
  },

  // 根据ID获取体测记录
  getPhysicalTest: async (testId) => {
    const response = await api.get(`/api/v1/physical-tests/${testId}`)
    return response.data
  },

  // 创建体测记录
  createPhysicalTest: async (testData) => {
    const response = await api.post('/api/v1/physical-tests', testData)
    return response.data
  },

  // 更新体测记录
  updatePhysicalTest: async (testId, testData) => {
    const response = await api.put(`/api/v1/physical-tests/${testId}`, testData)
    return response.data
  },

  // 删除体测记录
  deletePhysicalTest: async (testId) => {
    const response = await api.delete(`/api/v1/physical-tests/${testId}`)
    return response.data
  },

  // 获取体测统计
  getPhysicalTestStatistics: async (params = {}) => {
    const response = await api.get('/api/v1/physical-tests/statistics', { params })
    return response.data
  },

  // 批量导入体测数据
  importPhysicalTests: async (fileData) => {
    const formData = new FormData()
    formData.append('file', fileData)
    const response = await api.post('/api/v1/physical-tests/import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  }
}

// 用户管理API
export const userAPI = {
  // 获取用户列表
  getUsers: async (params = {}) => {
    const response = await api.get('/api/v1/users', { params })
    return response.data
  },

  // 根据ID获取用户
  getUser: async (userId) => {
    const response = await api.get(`/api/v1/users/${userId}`)
    return response.data
  },

  // 创建用户
  createUser: async (userData) => {
    const response = await api.post('/api/v1/users', userData)
    return response.data
  },

  // 更新用户
  updateUser: async (userId, userData) => {
    const response = await api.put(`/api/v1/users/${userId}`, userData)
    return response.data
  },

  // 删除用户
  deleteUser: async (userId) => {
    const response = await api.delete(`/api/v1/users/${userId}`)
    return response.data
  }
}

export default api