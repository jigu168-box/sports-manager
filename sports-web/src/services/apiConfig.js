// API 配置文件
// 在生产环境中，使用相对路径让代理处理
// 在开发环境中，直接连接本地后端
const API_CONFIG = {
  baseURL: '/api',  // 始终使用相对路径，让vite代理或nginx处理
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
};

export default API_CONFIG;