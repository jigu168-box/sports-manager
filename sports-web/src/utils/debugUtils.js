// 调试工具函数

/**
 * 安全的数组join操作
 * @param {any} arr - 要join的数组
 * @param {string} separator - 分隔符，默认为','
 * @returns {string} - join后的字符串
 */
export const safeJoin = (arr, separator = ',') => {
  if (!arr) {
    console.warn('safeJoin: 传入的参数为null或undefined', arr)
    return ''
  }
  
  if (!Array.isArray(arr)) {
    console.warn('safeJoin: 传入的参数不是数组', arr, typeof arr)
    return String(arr)
  }
  
  return arr.join(separator)
}

/**
 * 安全的字符串split操作
 * @param {any} str - 要split的字符串
 * @param {string} separator - 分隔符
 * @returns {Array} - split后的数组
 */
export const safeSplit = (str, separator) => {
  if (!str) {
    console.warn('safeSplit: 传入的参数为null或undefined', str)
    return []
  }
  
  if (typeof str !== 'string') {
    console.warn('safeSplit: 传入的参数不是字符串', str, typeof str)
    return [String(str)]
  }
  
  return str.split(separator)
}

/**
 * 安全的对象属性访问
 * @param {Object} obj - 对象
 * @param {string} path - 属性路径，如 'a.b.c'
 * @param {any} defaultValue - 默认值
 * @returns {any} - 属性值或默认值
 */
export const safeGet = (obj, path, defaultValue = undefined) => {
  if (!obj || typeof obj !== 'object') {
    return defaultValue
  }
  
  const keys = path.split('.')
  let result = obj
  
  for (const key of keys) {
    if (result === null || result === undefined || !(key in result)) {
      return defaultValue
    }
    result = result[key]
  }
  
  return result
}

/**
 * 调试日志函数
 * @param {string} component - 组件名
 * @param {string} action - 操作名
 * @param {any} data - 数据
 */
export const debugLog = (component, action, data) => {
  if (process.env.NODE_ENV === 'development') {
    console.group(`🐛 [${component}] ${action}`)
    console.log('数据:', data)
    console.log('数据类型:', typeof data)
    console.log('是否为数组:', Array.isArray(data))
    console.groupEnd()
  }
}

/**
 * 错误报告函数
 * @param {string} component - 组件名
 * @param {Error} error - 错误对象
 * @param {any} context - 上下文数据
 */
export const reportError = (component, error, context = {}) => {
  console.error(`❌ [${component}] 错误:`, error)
  console.error('上下文:', context)
  
  // 在生产环境中，这里可以发送错误报告到服务器
  if (process.env.NODE_ENV === 'production') {
    // 发送错误报告到监控服务
    // sendErrorReport(component, error, context)
  }
}

/**
 * 数据验证函数
 * @param {any} data - 要验证的数据
 * @param {string} expectedType - 期望的类型
 * @param {string} context - 上下文信息
 * @returns {boolean} - 验证结果
 */
export const validateData = (data, expectedType, context = '') => {
  const actualType = Array.isArray(data) ? 'array' : typeof data
  
  if (actualType !== expectedType) {
    console.warn(`⚠️ 数据类型不匹配 ${context}:`, {
      expected: expectedType,
      actual: actualType,
      data: data
    })
    return false
  }
  
  return true
}

export default {
  safeJoin,
  safeSplit,
  safeGet,
  debugLog,
  reportError,
  validateData
}