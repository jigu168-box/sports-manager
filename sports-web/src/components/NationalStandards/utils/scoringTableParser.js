/**
 * 评分表解析器
 * 用于解析和格式化评分表数据
 */

/**
 * 检查是否为时间格式（如 3'40'' 或 3'40"）
 * @param {string} str - 字符串
 * @returns {boolean}
 */
const isTimeFormat = (str) => {
  return /^\d+['′]\d+['"″]?$/.test(str.trim())
}

/**
 * 解析评分表条件字符串
 * @param {string} condition - 条件字符串，如 "13.5~18.1" 或 "≤13.4;18.2~20.3" 或 "3'40''"
 * @returns {Array} 解析后的条件数组
 */
export const parseCondition = (condition) => {
  if (!condition) return []
  
  // 处理分号分隔的多条件
  const parts = condition.split(';').map(p => p.trim())
  
  return parts.map(part => {
    // 范围：13.5~18.1 或 3'40''~4'20''
    if (part.includes('~')) {
      const [min, max] = part.split('~').map(v => v.trim())
      
      // 检查是否为时间格式
      if (isTimeFormat(min) || isTimeFormat(max)) {
        return { 
          type: 'range', 
          min: min, 
          max: max, 
          display: `${min}~${max}`,
          isTime: true
        }
      }
      
      return { 
        type: 'range', 
        min: Number(min), 
        max: Number(max), 
        display: `${min}~${max}`,
        isTime: false
      }
    }
    // 小于等于：≤13.4 或 ≤3'40''
    else if (part.startsWith('≤')) {
      const valueStr = part.substring(1).trim()
      
      if (isTimeFormat(valueStr)) {
        return { 
          type: 'lte', 
          value: valueStr, 
          display: `≤${valueStr}`,
          isTime: true
        }
      }
      
      return { 
        type: 'lte', 
        value: Number(valueStr), 
        display: `≤${Number(valueStr)}`,
        isTime: false
      }
    }
    // 大于等于：≥20.4 或 ≥3'40''
    else if (part.startsWith('≥')) {
      const valueStr = part.substring(1).trim()
      
      if (isTimeFormat(valueStr)) {
        return { 
          type: 'gte', 
          value: valueStr, 
          display: `≥${valueStr}`,
          isTime: true
        }
      }
      
      return { 
        type: 'gte', 
        value: Number(valueStr), 
        display: `≥${Number(valueStr)}`,
        isTime: false
      }
    }
    // 精确值：1700.0 或 3'40''
    else {
      if (isTimeFormat(part)) {
        return { 
          type: 'exact', 
          value: part, 
          display: part,
          isTime: true
        }
      }
      
      const value = Number(part.trim())
      return { 
        type: 'gte', 
        value, 
        display: `≥${value}`,
        isTime: false
      }
    }
  })
}

/**
 * 格式化评分表为可读文本
 * @param {Object} scoringTable - 评分表对象
 * @returns {Array} 格式化后的数组
 */
export const formatScoringTable = (scoringTable) => {
  if (!scoringTable || typeof scoringTable !== 'object') return []
  
  return Object.entries(scoringTable)
    .map(([score, condition]) => ({
      score: Number(score),
      condition: String(condition),
      parsed: parseCondition(String(condition))
    }))
    .sort((a, b) => b.score - a.score) // 按分数降序
}

/**
 * 将评分表数组转换回对象格式
 * @param {Array} entries - 评分表数组
 * @returns {Object} 评分表对象
 */
export const entriesToObject = (entries) => {
  const obj = {}
  entries.forEach(entry => {
    if (entry.condition && entry.condition.trim()) {
      obj[String(entry.score)] = entry.condition.trim()
    }
  })
  return obj
}

/**
 * 验证条件字符串格式
 * @param {string} condition - 条件字符串
 * @returns {Object} { valid: boolean, error: string }
 */
export const validateCondition = (condition) => {
  if (!condition || !condition.trim()) {
    return { valid: false, error: '条件不能为空' }
  }
  
  try {
    const parsed = parseCondition(condition)
    if (parsed.length === 0) {
      return { valid: false, error: '无法解析条件' }
    }
    
    // 检查是否有无效的数值
    for (const item of parsed) {
      // 跳过时间格式的验证
      if (item.isTime) {
        continue
      }
      
      if (item.type === 'range') {
        if (isNaN(item.min) || isNaN(item.max)) {
          return { valid: false, error: '范围值必须是数字' }
        }
        if (item.min >= item.max) {
          return { valid: false, error: '范围的最小值必须小于最大值' }
        }
      } else {
        if (isNaN(item.value)) {
          return { valid: false, error: '条件值必须是数字' }
        }
      }
    }
    
    return { valid: true, error: null }
  } catch (error) {
    return { valid: false, error: '条件格式错误: ' + error.message }
  }
}
