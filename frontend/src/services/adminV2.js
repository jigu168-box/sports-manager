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