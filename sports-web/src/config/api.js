// API配置 - V2迁移完成版本
export const API_CONFIG = {
  V1_BASE: '/api/v1',
  V2_BASE: '/api/v2',
  USE_V2: true, // 已迁移到V2
  FALLBACK_TO_V1: false // V2稳定运行，无需回退
}

export const API_ENDPOINTS = {
  // 认证端点 (V2)
  AUTH: {
    LOGIN: '/auth/login',
    LOGOUT: '/auth/logout',
    REGISTER: '/auth/register',
    REFRESH: '/auth/refresh',
    ME: '/auth/me',
    CHANGE_PASSWORD: '/auth/change-password'
  },
  
  // 管理员用户管理端点 (V2)
  ADMIN_USERS: {
    LIST: '/admin/users/',
    CREATE: '/admin/users/',
    UPDATE: '/admin/users/{id}',
    DELETE: '/admin/users/{id}',
    UPDATE_ROLE: '/admin/users/{id}/role',
    UPDATE_STATUS: '/admin/users/{id}/status',
    RESET_PASSWORD: '/admin/users/{id}/reset-password'
  },
  
  // 系统管理端点 (V2)
  ADMIN_SYSTEM: {
    INFO: '/admin/system/info',
    HEALTH: '/admin/system/health',
    LOGS: '/admin/system/logs',
    BACKUP: '/admin/system/backup'
  },
  
  // 学生管理端点 (V2)
  STUDENTS: {
    LIST: '/academic/students/',
    CREATE: '/academic/students/',
    UPDATE: '/academic/students/{id}',
    DELETE: '/academic/students/{id}',
    BATCH_IMPORT: '/academic/students/batch-import',
    CLASSES: '/academic/students/{id}/classes',
    ASSIGN_CLASS: '/academic/students/{id}/classes'
  },
  
  // 班级管理端点 (V2)
  CLASSES: {
    LIST: '/academic/classes/',
    CREATE: '/academic/classes/',
    UPDATE: '/academic/classes/{id}',
    DELETE: '/academic/classes/{id}',
    DELETE_ALL: '/academic/classes/deleteAll',
    EXPORT: '/academic/classes/export',
    BY_CODE: '/academic/classes/code/{code}'
  },
  
  // 体测管理端点 (V2)
  SPORTS_TESTS: {
    LIST: '/sports/tests/',
    CREATE: '/sports/tests/',
    UPDATE: '/sports/tests/{id}',
    DELETE: '/sports/tests/{id}',
    BATCH_IMPORT: '/sports/tests/batch-import',
    STATISTICS: '/sports/tests/statistics/summary',
    STANDARDS: '/sports/tests/standards/national'
  },
  
  // 学年管理端点 (V2)
  ACADEMIC_YEAR: {
    CURRENT: '/academic-year/current',
    OPTIONS: '/academic-year/options',
    SET_CURRENT: '/academic-year/current',
    MIGRATE_DATA: '/academic-year/migrate-data',
    STATISTICS: '/academic-year/statistics',
    HEALTH: '/academic-year/health'
  },
  
  // 学年升级端点 (V2)
  ACADEMIC_YEAR_PROMOTION: {
    ANALYZE: '/academic-year-promotion/analyze',
    PREVIEW: '/academic-year-promotion/preview',
    CREATE_CLASSES: '/academic-year-promotion/create-classes',
    PROMOTE_STUDENTS: '/academic-year-promotion/promote-students',
    EXECUTE_FULL: '/academic-year-promotion/execute-full',
    HISTORY: '/academic-year-promotion/promotion-history',
    GRADE_MAPPING: '/academic-year-promotion/grade-mapping'
  }
}

// API客户端配置
export const getApiUrl = (endpoint) => {
  const base = API_CONFIG.USE_V2 ? API_CONFIG.V2_BASE : API_CONFIG.V1_BASE
  return `${base}${endpoint}`
}

// 请求配置
export const REQUEST_CONFIG = {
  timeout: 30000, // 30秒超时
  headers: {
    'Content-Type': 'application/json',
  }
}

console.log('✅ API配置已加载 - 使用V2版本')