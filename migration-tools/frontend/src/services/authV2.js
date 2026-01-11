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