import api from './api';

export const authService = {
  // 用户登录
  login: async (username, password) => {
    const response = await api.post('/auth/login', {
      username,
      password
    });
    return response.data;
  },

  // 用户注册
  register: async (userData) => {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },

  // 获取当前用户信息
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },

  // 更新当前用户信息
  updateCurrentUser: async (userData) => {
    const response = await api.put('/auth/me', userData);
    return response.data;
  },

  // 修改密码
  changePassword: async (passwordData) => {
    const response = await api.post('/auth/change-password', passwordData);
    return response.data;
  },

  // 刷新令牌
  refreshToken: async () => {
    const response = await api.post('/auth/refresh');
    return response.data;
  },

  // 用户登出
  logout: async () => {
    const response = await api.post('/auth/logout');
    return response.data;
  },

  // 获取用户详细资料
  getProfile: async () => {
    const response = await api.get('/auth/profile');
    return response.data;
  },

  // 更新用户详细资料
  updateProfile: async (profileData) => {
    const response = await api.put('/auth/profile', profileData);
    return response.data;
  },

  // 上传用户头像
  uploadAvatar: async (formData) => {
    const response = await api.post('/auth/profile/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  },

  // 获取用户设置
  getSettings: async () => {
    const response = await api.get('/auth/settings');
    return response.data;
  },

  // 更新用户设置
  updateSettings: async (settingsData) => {
    const response = await api.put('/auth/settings', settingsData);
    return response.data;
  },

  // 获取登录历史
  getLoginHistory: async (page = 1, limit = 20) => {
    const response = await api.get('/auth/login-history', {
      params: { page, limit }
    });
    return response.data;
  }
};