import axios from 'axios';
import API_CONFIG from './apiV2Config';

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
    console.log(`API [${response.config.method.toUpperCase()}] ${response.config.url} - ${duration}ms`);
    
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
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