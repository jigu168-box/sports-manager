// API V2 配置文件
const API_V2_CONFIG = {
  baseURL: process.env.NODE_ENV === 'production' 
    ? 'https://your-domain.com/api/v2'
    : 'http://localhost:8001/api/v2',
  timeout: 30000, // 增加到30秒
  headers: {
    'Content-Type': 'application/json',
  }
};

export default API_V2_CONFIG;