#!/usr/bin/env node
/**
 * 自动创建V2 API服务文件的脚本
 * 使用方法: node create-v2-services.js
 */

const fs = require('fs');
const path = require('path');

// 服务文件模板
const templates = {
  apiV2Config: `// API V2 配置文件
const API_V2_CONFIG = {
  baseURL: process.env.NODE_ENV === 'production' 
    ? 'https://your-domain.com/api/v2'
    : 'http://localhost:8001/api/v2',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
};

export default API_V2_CONFIG;`,

  apiV2Base: `import axios from 'axios';
import API_V2_CONFIG from './apiV2Config';

// 创建axios实例
const apiV2 = axios.create(API_V2_CONFIG);

// 请求拦截器
apiV2.interceptors.request.use(
  (config) => {
    // 添加开始时间用于性能监控
    config.metadata = { startTime: Date.now() };
    
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = \`Bearer \${token}\`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 响应拦截器
apiV2.interceptors.response.use(
  (response) => {
    // 性能监控
    const duration = Date.now() - response.config.metadata.startTime;
    console.log(\`API V2 [\${response.config.method.toUpperCase()}] \${response.config.url} - \${duration}ms\`);
    
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    
    // 错误监控
    const duration = error.config ? Date.now() - error.config.metadata.startTime : 0;
    console.error(\`API V2 Error [\${error.config?.method?.toUpperCase()}] \${error.config?.url} - \${duration}ms\`, error);
    
    return Promise.reject(error);
  }
);

export default apiV2;`,

  authV2Service: `import apiV2 from './apiV2';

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
};`,

  indexFile: `// API V2 服务统一导出
export { default as apiV2 } from './apiV2';
export { default as API_V2_CONFIG } from './apiV2Config';
export { authV2Service } from './authV2';
export { adminV2Service } from './adminV2';
export { academicV2Service } from './academicV2';
export { sportsV2Service } from './sportsV2';`
};

// 创建目录和文件的函数
function createFile(filePath, content) {
  const dir = path.dirname(filePath);
  
  // 确保目录存在
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
    console.log(`✅ 创建目录: ${dir}`);
  }
  
  // 创建文件
  fs.writeFileSync(filePath, content);
  console.log(`✅ 创建文件: ${filePath}`);
}

// 主函数
function createV2Services() {
  console.log('🚀 开始创建API V2服务文件...\n');
  
  const servicesDir = 'frontend/src/services';
  
  // 创建基础文件
  createFile(`${servicesDir}/apiV2Config.js`, templates.apiV2Config);
  createFile(`${servicesDir}/apiV2.js`, templates.apiV2Base);
  createFile(`${servicesDir}/authV2.js`, templates.authV2Service);
  createFile(`${servicesDir}/index.js`, templates.indexFile);
  
  console.log('\n🎉 API V2服务文件创建完成！');
  console.log('\n📝 下一步：');
  console.log('1. 根据需要修改 apiV2Config.js 中的配置');
  console.log('2. 创建其他服务文件 (adminV2.js, academicV2.js, sportsV2.js)');
  console.log('3. 在组件中导入并使用新的服务');
}

// 执行脚本
if (require.main === module) {
  createV2Services();
}

module.exports = { createV2Services, templates };