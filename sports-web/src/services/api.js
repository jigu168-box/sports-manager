import axios from 'axios';
import API_CONFIG from './apiConfig';

// 创建axios实例
const api = axios.create(API_CONFIG);

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 添加开始时间用于性能监控
    config.metadata = { startTime: Date.now() };

    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    // 性能监控
    const duration = Date.now() - response.config.metadata.startTime;
    // console.log(`API [${response.config.method.toUpperCase()}] ${response.config.url} - ${duration}ms`);

    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // 核心修正：如果当前正处于裁判移动端页面，绝对不能跳转到 /login
      // 因为该页面使用的是“口令访问”，而不是标准的账户登录系统
      const isMobileRefereePage = window.location.pathname.includes('/sports-meet/referee-mobile/');
      const isPublicLivePage = window.location.pathname.includes('/sports-meet/live');

      if (isMobileRefereePage || isPublicLivePage || error.config.url.includes('/sports/')) {
        console.warn('Suppressing 401 redirect to protect mobile access flow:', error.config.url);
        return Promise.reject(error);
      }
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }

    // 错误监控
    const duration = error.config ? Date.now() - error.config.metadata.startTime : 0;
    console.error(`API Error [${error.config?.method?.toUpperCase()}] ${error.config?.url} - ${duration}ms`, error);

    return Promise.reject(error);
  }
);

export default api;