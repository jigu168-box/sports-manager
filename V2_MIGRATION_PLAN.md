# API V2 迁移实施计划

## 概述

本文档提供了从API V1迁移到V2的详细步骤，确保平滑过渡且不影响现有功能。

## 迁移策略

采用**渐进式迁移**策略：
- 保持V1和V2并行运行
- 逐步迁移前端模块
- 充分测试后再移除V1

## 迁移时间线

**总预计时间：2-3周**

### 第一阶段：准备工作 (2-3天)
### 第二阶段：前端API服务层迁移 (3-4天)
### 第三阶段：前端组件逐步迁移 (7-10天)
### 第四阶段：测试和优化 (2-3天)
### 第五阶段：清理和上线 (1-2天)

---

## 第一阶段：准备工作 (2-3天)

### Day 1: 环境准备和备份

#### 1.1 创建备份
```bash
# 备份数据库
cp sports_teaching.db sports_teaching_backup_$(date +%Y%m%d).db

# 备份前端代码
cp -r frontend frontend_backup_$(date +%Y%m%d)

# 备份后端代码 (已完成)
# cp -r backend backend_backup_$(date +%Y%m%d)
```

#### 1.2 验证V2 API状态
```bash
# 运行基础测试
python test_api_v2.py

# 运行扩展测试
python test_api_v2_extended.py

# 检查API文档
# 访问 http://localhost:8001/docs
```

#### 1.3 创建迁移分支
```bash
git checkout -b feature/api-v2-migration
git add .
git commit -m "开始API V2迁移 - 备份当前状态"
```

### Day 2-3: 前端API服务层准备

#### 2.1 创建V2 API服务文件
```bash
# 在frontend/src/services/目录下创建
touch frontend/src/services/apiV2.js
touch frontend/src/services/apiV2Config.js
```

#### 2.2 分析现有API调用
```bash
# 统计V1 API调用
grep -r "api/v1" frontend/src/ > v1_api_usage.txt
```

---

## 第二阶段：前端API服务层迁移 (3-4天)

### Day 4: 创建V2 API配置和基础服务

#### 3.1 创建V2 API配置文件

创建 `frontend/src/services/apiV2Config.js`:
```javascript
// API V2 配置文件
const API_V2_CONFIG = {
  baseURL: process.env.NODE_ENV === 'production' 
    ? 'https://your-domain.com/api/v2'
    : 'http://localhost:8001/api/v2',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
};

export default API_V2_CONFIG;
```

#### 3.2 创建V2 API基础服务

创建 `frontend/src/services/apiV2.js`:
```javascript
import axios from 'axios';
import API_V2_CONFIG from './apiV2Config';

// 创建axios实例
const apiV2 = axios.create(API_V2_CONFIG);

// 请求拦截器
apiV2.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 响应拦截器
apiV2.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiV2;
```

### Day 5: 创建V2认证服务

创建 `frontend/src/services/authV2.js`:
```javascript
import apiV2 from './apiV2';

export const authV2Service = {
  // 用户登录
  login: async (username, password) => {
    const response = await apiV2.post('/auth/login', {
      username,
      password
    });
    return response.data;
  },

  // 用户注册
  register: async (userData) => {
    const response = await apiV2.post('/auth/register', userData);
    return response.data;
  },

  // 获取当前用户信息
  getCurrentUser: async () => {
    const response = await apiV2.get('/auth/me');
    return response.data;
  },

  // 更新当前用户信息
  updateCurrentUser: async (userData) => {
    const response = await apiV2.put('/auth/me', userData);
    return response.data;
  },

  // 修改密码
  changePassword: async (passwordData) => {
    const response = await apiV2.post('/auth/change-password', passwordData);
    return response.data;
  },

  // 刷新令牌
  refreshToken: async () => {
    const response = await apiV2.post('/auth/refresh');
    return response.data;
  },

  // 用户登出
  logout: async () => {
    const response = await apiV2.post('/auth/logout');
    return response.data;
  }
};
```

### Day 6: 创建V2管理员服务

创建 `frontend/src/services/adminV2.js`:
```javascript
import apiV2 from './apiV2';

export const adminV2Service = {
  // 用户管理
  users: {
    // 获取用户列表
    getList: async (params = {}) => {
      const response = await apiV2.get('/admin/users/', { params });
      return response.data;
    },

    // 获取用户详情
    getById: async (userId) => {
      const response = await apiV2.get(`/admin/users/${userId}`);
      return response.data;
    },

    // 创建用户
    create: async (userData) => {
      const response = await apiV2.post('/admin/users/', userData);
      return response.data;
    },

    // 更新用户
    update: async (userId, userData) => {
      const response = await apiV2.put(`/admin/users/${userId}`, userData);
      return response.data;
    },

    // 删除用户
    delete: async (userId) => {
      const response = await apiV2.delete(`/admin/users/${userId}`);
      return response.data;
    },

    // 更新用户角色
    updateRole: async (userId, role) => {
      const response = await apiV2.put(`/admin/users/${userId}/role`, { role });
      return response.data;
    },

    // 切换用户状态
    toggleStatus: async (userId, status) => {
      const response = await apiV2.put(`/admin/users/${userId}/status`, { status });
      return response.data;
    },

    // 重置用户密码
    resetPassword: async (userId, passwordData) => {
      const response = await apiV2.post(`/admin/users/${userId}/reset-password`, passwordData);
      return response.data;
    }
  },

  // 系统管理
  system: {
    // 获取系统信息
    getInfo: async () => {
      const response = await apiV2.get('/admin/system/info');
      return response.data;
    },

    // 系统健康检查
    healthCheck: async () => {
      const response = await apiV2.get('/admin/system/health');
      return response.data;
    },

    // 获取系统统计
    getStatistics: async () => {
      const response = await apiV2.get('/admin/system/statistics');
      return response.data;
    },

    // 获取系统日志
    getLogs: async (params = {}) => {
      const response = await apiV2.get('/admin/system/logs', { params });
      return response.data;
    },

    // 创建系统备份
    createBackup: async () => {
      const response = await apiV2.post('/admin/system/backup');
      return response.data;
    },

    // 列出系统备份
    listBackups: async () => {
      const response = await apiV2.get('/admin/system/backups');
      return response.data;
    },

    // 切换维护模式
    toggleMaintenance: async (maintenanceData) => {
      const response = await apiV2.post('/admin/system/maintenance', maintenanceData);
      return response.data;
    },

    // 清理系统缓存
    clearCache: async () => {
      const response = await apiV2.post('/admin/system/clear-cache');
      return response.data;
    }
  }
};
```

### Day 7: 创建V2学术管理服务

创建 `frontend/src/services/academicV2.js`:
```javascript
import apiV2 from './apiV2';

export const academicV2Service = {
  // 学生管理
  students: {
    // 获取学生列表
    getList: async (params = {}) => {
      const response = await apiV2.get('/academic/students/', { params });
      return response.data;
    },

    // 获取学生详情
    getById: async (studentId) => {
      const response = await apiV2.get(`/academic/students/${studentId}`);
      return response.data;
    },

    // 创建学生
    create: async (studentData) => {
      const response = await apiV2.post('/academic/students/', studentData);
      return response.data;
    },

    // 更新学生
    update: async (studentId, studentData) => {
      const response = await apiV2.put(`/academic/students/${studentId}`, studentData);
      return response.data;
    },

    // 删除学生
    delete: async (studentId) => {
      const response = await apiV2.delete(`/academic/students/${studentId}`);
      return response.data;
    },

    // 批量导入学生
    batchImport: async (importData) => {
      const response = await apiV2.post('/academic/students/batch-import', importData);
      return response.data;
    },

    // 获取学生班级历史
    getClasses: async (studentId) => {
      const response = await apiV2.get(`/academic/students/${studentId}/classes`);
      return response.data;
    },

    // 分配学生到班级
    assignToClass: async (studentId, assignmentData) => {
      const response = await apiV2.post(`/academic/students/${studentId}/classes`, assignmentData);
      return response.data;
    },

    // 从班级移除学生
    removeFromClass: async (studentId, classId, params) => {
      const response = await apiV2.delete(`/academic/students/${studentId}/classes/${classId}`, { params });
      return response.data;
    }
  },

  // 班级管理
  classes: {
    // 获取班级列表
    getList: async (params = {}) => {
      const response = await apiV2.get('/academic/classes/', { params });
      return response.data;
    },

    // 获取班级详情
    getById: async (classId) => {
      const response = await apiV2.get(`/academic/classes/${classId}`);
      return response.data;
    },

    // 根据编码获取班级
    getByCode: async (classCode) => {
      const response = await apiV2.get(`/academic/classes/code/${classCode}`);
      return response.data;
    },

    // 创建班级
    create: async (classData) => {
      const response = await apiV2.post('/academic/classes/', classData);
      return response.data;
    },

    // 更新班级
    update: async (classId, classData) => {
      const response = await apiV2.put(`/academic/classes/${classId}`, classData);
      return response.data;
    },

    // 删除班级
    delete: async (classId) => {
      const response = await apiV2.delete(`/academic/classes/${classId}`);
      return response.data;
    },

    // 获取班级学生
    getStudents: async (classId, params = {}) => {
      const response = await apiV2.get(`/academic/classes/${classId}/students`, { params });
      return response.data;
    },

    // 班级编码工具
    codes: {
      // 生成班级编码
      generate: async (params) => {
        const response = await apiV2.get('/academic/classes/codes/generate', { params });
        return response.data;
      },

      // 解析班级编码
      parse: async (classCode) => {
        const response = await apiV2.get(`/academic/classes/codes/parse/${classCode}`);
        return response.data;
      },

      // 验证班级编码
      validate: async (classCode) => {
        const response = await apiV2.get(`/academic/classes/codes/validate/${classCode}`);
        return response.data;
      },

      // 搜索班级编码
      search: async (params) => {
        const response = await apiV2.get('/academic/classes/codes/search', { params });
        return response.data;
      },

      // 获取编码统计
      getStatistics: async () => {
        const response = await apiV2.get('/academic/classes/codes/statistics');
        return response.data;
      }
    }
  }
};
```

---

## 第三阶段：前端组件逐步迁移 (7-10天)

### Day 8-9: 迁移认证相关组件

#### 8.1 更新Redux Store (如果使用)

更新 `frontend/src/store/authSlice.js`:
```javascript
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { authV2Service } from '../services/authV2';

// 使用V2 API的异步thunks
export const loginV2 = createAsyncThunk(
  'auth/loginV2',
  async ({ username, password }, { rejectWithValue }) => {
    try {
      const response = await authV2Service.login(username, password);
      localStorage.setItem('token', response.access_token);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const getCurrentUserV2 = createAsyncThunk(
  'auth/getCurrentUserV2',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authV2Service.getCurrentUser();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

// 更新slice以支持V2
const authSlice = createSlice({
  name: 'auth',
  initialState: {
    user: null,
    token: localStorage.getItem('token'),
    isLoading: false,
    error: null,
    apiVersion: 'v2' // 添加版本标识
  },
  reducers: {
    // 现有reducers...
    switchApiVersion: (state, action) => {
      state.apiVersion = action.payload;
    }
  },
  extraReducers: (builder) => {
    builder
      // V2 登录
      .addCase(loginV2.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(loginV2.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user_info;
        state.token = action.payload.access_token;
      })
      .addCase(loginV2.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      })
      // V2 获取当前用户
      .addCase(getCurrentUserV2.fulfilled, (state, action) => {
        state.user = action.payload;
      });
  }
});

export const { switchApiVersion } = authSlice.actions;
export default authSlice.reducer;
```

#### 8.2 更新登录组件

更新登录组件以支持V2 API:
```javascript
// 在组件中添加版本切换
const LoginComponent = () => {
  const dispatch = useDispatch();
  const { apiVersion } = useSelector(state => state.auth);
  
  const handleLogin = async (formData) => {
    if (apiVersion === 'v2') {
      await dispatch(loginV2(formData));
    } else {
      await dispatch(login(formData)); // 保留V1作为备用
    }
  };

  // 添加版本切换按钮（仅开发环境）
  const toggleApiVersion = () => {
    const newVersion = apiVersion === 'v1' ? 'v2' : 'v1';
    dispatch(switchApiVersion(newVersion));
  };

  return (
    <div>
      {/* 登录表单 */}
      {process.env.NODE_ENV === 'development' && (
        <button onClick={toggleApiVersion}>
          当前API版本: {apiVersion} (点击切换)
        </button>
      )}
    </div>
  );
};
```

### Day 10-12: 迁移用户管理组件

#### 10.1 创建V2用户管理Hook

创建 `frontend/src/hooks/useUsersV2.js`:
```javascript
import { useState, useEffect } from 'react';
import { adminV2Service } from '../services/adminV2';

export const useUsersV2 = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [pagination, setPagination] = useState({
    page: 1,
    pageSize: 10,
    total: 0
  });

  const fetchUsers = async (params = {}) => {
    setLoading(true);
    setError(null);
    try {
      const response = await adminV2Service.users.getList({
        page: pagination.page,
        page_size: pagination.pageSize,
        ...params
      });
      setUsers(response.items);
      setPagination(prev => ({
        ...prev,
        total: response.total,
        page: response.page
      }));
    } catch (err) {
      setError(err.response?.data?.error || err.message);
    } finally {
      setLoading(false);
    }
  };

  const createUser = async (userData) => {
    try {
      const newUser = await adminV2Service.users.create(userData);
      await fetchUsers(); // 刷新列表
      return newUser;
    } catch (err) {
      throw err;
    }
  };

  const updateUser = async (userId, userData) => {
    try {
      const updatedUser = await adminV2Service.users.update(userId, userData);
      await fetchUsers(); // 刷新列表
      return updatedUser;
    } catch (err) {
      throw err;
    }
  };

  const deleteUser = async (userId) => {
    try {
      await adminV2Service.users.delete(userId);
      await fetchUsers(); // 刷新列表
    } catch (err) {
      throw err;
    }
  };

  useEffect(() => {
    fetchUsers();
  }, [pagination.page, pagination.pageSize]);

  return {
    users,
    loading,
    error,
    pagination,
    fetchUsers,
    createUser,
    updateUser,
    deleteUser,
    setPagination
  };
};
```

#### 10.2 更新用户管理组件

```javascript
import { useUsersV2 } from '../hooks/useUsersV2';

const UserManagementV2 = () => {
  const {
    users,
    loading,
    error,
    pagination,
    fetchUsers,
    createUser,
    updateUser,
    deleteUser,
    setPagination
  } = useUsersV2();

  // 组件逻辑保持不变，只是使用新的hook
  return (
    <div>
      {/* 用户管理界面 */}
    </div>
  );
};
```

### Day 13-15: 迁移学生和班级管理组件

按照类似的模式迁移学生和班级管理组件：

1. 创建对应的hooks (`useStudentsV2.js`, `useClassesV2.js`)
2. 更新组件以使用新的hooks
3. 保留V1作为备用选项

### Day 16-17: 迁移其他功能组件

迁移剩余的功能组件，如：
- 仪表板组件
- 报表组件
- 设置组件

---

## 第四阶段：测试和优化 (2-3天)

### Day 18-19: 全面测试

#### 18.1 功能测试清单

创建 `frontend/tests/v2-migration-checklist.md`:
```markdown
# V2迁移功能测试清单

## 认证功能
- [ ] 用户登录
- [ ] 用户注册
- [ ] 获取当前用户信息
- [ ] 修改密码
- [ ] 令牌刷新
- [ ] 用户登出

## 用户管理
- [ ] 用户列表查看
- [ ] 用户创建
- [ ] 用户编辑
- [ ] 用户删除
- [ ] 角色管理
- [ ] 状态切换

## 学生管理
- [ ] 学生列表查看
- [ ] 学生搜索和过滤
- [ ] 学生创建
- [ ] 学生编辑
- [ ] 学生删除
- [ ] 批量导入
- [ ] 班级分配

## 班级管理
- [ ] 班级列表查看
- [ ] 班级创建
- [ ] 班级编辑
- [ ] 班级删除
- [ ] 班级编码功能
- [ ] 学生管理

## 系统管理
- [ ] 系统信息查看
- [ ] 健康检查
- [ ] 系统统计
- [ ] 日志查看
- [ ] 备份管理

## 性能测试
- [ ] 页面加载速度
- [ ] API响应时间
- [ ] 大数据量处理
- [ ] 并发用户测试
```

#### 18.2 自动化测试

创建前端自动化测试：
```javascript
// frontend/src/tests/v2-api.test.js
import { authV2Service, adminV2Service, academicV2Service } from '../services';

describe('API V2 Integration Tests', () => {
  let authToken;

  beforeAll(async () => {
    // 登录获取token
    const loginResponse = await authV2Service.login('admin', 'admin123');
    authToken = loginResponse.access_token;
  });

  describe('Auth Service', () => {
    test('should login successfully', async () => {
      const response = await authV2Service.login('admin', 'admin123');
      expect(response.access_token).toBeDefined();
      expect(response.user_info).toBeDefined();
    });

    test('should get current user', async () => {
      const user = await authV2Service.getCurrentUser();
      expect(user.username).toBe('admin');
    });
  });

  describe('Admin Service', () => {
    test('should get users list', async () => {
      const response = await adminV2Service.users.getList();
      expect(response.items).toBeDefined();
      expect(Array.isArray(response.items)).toBe(true);
    });

    test('should get system info', async () => {
      const info = await adminV2Service.system.getInfo();
      expect(info.app_name).toBeDefined();
    });
  });

  describe('Academic Service', () => {
    test('should get students list', async () => {
      const response = await academicV2Service.students.getList();
      expect(response.items).toBeDefined();
    });

    test('should get classes list', async () => {
      const response = await academicV2Service.classes.getList();
      expect(response.items).toBeDefined();
    });
  });
});
```

### Day 20: 性能优化

#### 20.1 API调用优化

```javascript
// 创建API缓存机制
import { useState, useEffect, useRef } from 'react';

export const useApiCache = (apiCall, dependencies = [], cacheTime = 5 * 60 * 1000) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const cacheRef = useRef(new Map());

  const getCacheKey = () => JSON.stringify(dependencies);

  const fetchData = async () => {
    const cacheKey = getCacheKey();
    const cached = cacheRef.current.get(cacheKey);
    
    if (cached && Date.now() - cached.timestamp < cacheTime) {
      setData(cached.data);
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      const result = await apiCall();
      setData(result);
      cacheRef.current.set(cacheKey, {
        data: result,
        timestamp: Date.now()
      });
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, dependencies);

  return { data, loading, error, refetch: fetchData };
};
```

#### 20.2 错误处理优化

```javascript
// 创建全局错误处理
import { createContext, useContext, useState } from 'react';

const ErrorContext = createContext();

export const ErrorProvider = ({ children }) => {
  const [errors, setErrors] = useState([]);

  const addError = (error) => {
    const errorObj = {
      id: Date.now(),
      message: error.message || '发生未知错误',
      type: error.type || 'error',
      timestamp: new Date()
    };
    setErrors(prev => [...prev, errorObj]);
  };

  const removeError = (id) => {
    setErrors(prev => prev.filter(error => error.id !== id));
  };

  const clearErrors = () => {
    setErrors([]);
  };

  return (
    <ErrorContext.Provider value={{ errors, addError, removeError, clearErrors }}>
      {children}
    </ErrorContext.Provider>
  );
};

export const useError = () => {
  const context = useContext(ErrorContext);
  if (!context) {
    throw new Error('useError must be used within ErrorProvider');
  }
  return context;
};
```

---

## 第五阶段：清理和上线 (1-2天)

### Day 21: 最终验证和清理

#### 21.1 最终测试检查

```bash
# 运行所有测试
npm test

# 检查代码质量
npm run lint

# 构建生产版本
npm run build

# 测试生产构建
npm run preview
```

#### 21.2 创建版本切换机制

```javascript
// 创建版本管理器
class ApiVersionManager {
  constructor() {
    this.currentVersion = localStorage.getItem('apiVersion') || 'v2';
  }

  setVersion(version) {
    this.currentVersion = version;
    localStorage.setItem('apiVersion', version);
    window.location.reload(); // 重新加载应用
  }

  getVersion() {
    return this.currentVersion;
  }

  isV2() {
    return this.currentVersion === 'v2';
  }

  // 紧急回滚到V1
  emergencyRollback() {
    this.setVersion('v1');
    console.warn('已紧急回滚到API V1');
  }
}

export const apiVersionManager = new ApiVersionManager();
```

#### 21.3 部署准备

创建部署脚本 `deploy-v2.sh`:
```bash
#!/bin/bash

echo "开始部署API V2版本..."

# 备份当前版本
cp -r frontend/dist frontend/dist_backup_$(date +%Y%m%d_%H%M%S)

# 构建新版本
cd frontend
npm run build

# 更新环境变量
echo "REACT_APP_API_VERSION=v2" >> .env.production

# 重启服务
pm2 restart sports-teaching-frontend

echo "API V2部署完成！"
echo "如需回滚，请运行: ./rollback-v1.sh"
```

创建回滚脚本 `rollback-v1.sh`:
```bash
#!/bin/bash

echo "开始回滚到API V1..."

# 恢复环境变量
sed -i 's/REACT_APP_API_VERSION=v2/REACT_APP_API_VERSION=v1/' frontend/.env.production

# 重启服务
pm2 restart sports-teaching-frontend

echo "已回滚到API V1"
```

### Day 22: 上线和监控

#### 22.1 上线步骤

1. **灰度发布**（推荐）
   ```javascript
   // 只对部分用户启用V2
   const shouldUseV2 = () => {
     const userId = getCurrentUserId();
     const rolloutPercentage = 20; // 20%的用户使用V2
     return (userId % 100) < rolloutPercentage;
   };
   ```

2. **全量发布**
   ```bash
   # 执行部署脚本
   ./deploy-v2.sh
   ```

#### 22.2 监控设置

```javascript
// 添加API性能监控
const apiMonitor = {
  logApiCall: (endpoint, method, duration, success) => {
    const logData = {
      endpoint,
      method,
      duration,
      success,
      timestamp: new Date().toISOString(),
      version: 'v2'
    };
    
    // 发送到监控服务
    if (window.gtag) {
      window.gtag('event', 'api_call', {
        custom_parameter_1: endpoint,
        custom_parameter_2: method,
        value: duration
      });
    }
    
    console.log('API Monitor:', logData);
  }
};

// 在API拦截器中使用
apiV2.interceptors.response.use(
  (response) => {
    const duration = Date.now() - response.config.metadata.startTime;
    apiMonitor.logApiCall(
      response.config.url,
      response.config.method,
      duration,
      true
    );
    return response;
  },
  (error) => {
    const duration = Date.now() - error.config.metadata.startTime;
    apiMonitor.logApiCall(
      error.config.url,
      error.config.method,
      duration,
      false
    );
    return Promise.reject(error);
  }
);
```

---

## 风险控制和应急预案

### 风险识别

1. **API兼容性问题**
   - 风险：V2 API响应格式与前端期望不匹配
   - 缓解：充分的集成测试和类型检查

2. **性能问题**
   - 风险：V2 API响应时间过长
   - 缓解：性能监控和缓存机制

3. **用户体验中断**
   - 风险：迁移过程中功能不可用
   - 缓解：渐进式迁移和快速回滚机制

### 应急预案

1. **立即回滚**
   ```bash
   # 紧急回滚命令
   ./rollback-v1.sh
   ```

2. **部分回滚**
   ```javascript
   // 在前端代码中添加紧急开关
   if (window.EMERGENCY_USE_V1) {
     return useV1Api();
   }
   ```

3. **问题排查**
   - 检查API服务状态
   - 查看错误日志
   - 验证网络连接
   - 检查认证状态

---

## 成功标准

### 技术指标

- [ ] 所有V1功能在V2中正常工作
- [ ] API响应时间不超过V1的120%
- [ ] 错误率低于1%
- [ ] 前端构建大小增长不超过10%

### 业务指标

- [ ] 用户登录成功率≥99%
- [ ] 数据操作成功率≥99%
- [ ] 用户投诉数量不增加
- [ ] 系统可用性≥99.9%

### 用户体验指标

- [ ] 页面加载时间不增加
- [ ] 操作响应时间不增加
- [ ] 界面功能完全一致
- [ ] 用户无需重新学习

---

## 总结

这个迁移计划采用渐进式策略，确保：

1. **零停机迁移** - V1和V2并行运行
2. **风险可控** - 每个阶段都有回滚机制
3. **充分测试** - 功能、性能、用户体验全面验证
4. **监控完善** - 实时监控迁移效果

按照这个计划执行，可以安全、平稳地完成API V2迁移，为系统带来更好的架构和扩展性。