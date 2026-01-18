/**
 * 数据验证器
 * 用于验证评分表数据的完整性和正确性
 */

import { validateCondition } from './scoringTableParser'

/**
 * 验证评分表
 * @param {Object} scoringTable - 评分表对象
 * @returns {Object} { valid: boolean, errors: Array, warnings: Array }
 */
export const validateScoringTable = (scoringTable) => {
  const errors = []
  const warnings = []
  
  // 检查是否为空
  if (!scoringTable || typeof scoringTable !== 'object') {
    errors.push('评分表不能为空')
    return { valid: false, errors, warnings }
  }
  
  const entries = Object.entries(scoringTable)
  
  if (entries.length === 0) {
    errors.push('评分表至少需要一个分数档次')
    return { valid: false, errors, warnings }
  }
  
  // 提取所有分数并排序
  const scores = entries.map(([score]) => Number(score)).sort((a, b) => b - a)
  
  // 检查是否包含100分
  if (!scores.includes(100)) {
    errors.push('评分表必须包含100分档次')
  }
  
  // 检查是否包含60分（及格线）
  if (!scores.includes(60)) {
    warnings.push('建议包含60分档次（及格线）')
  }
  
  // 检查分数是否递减且连续
  for (let i = 0; i < scores.length - 1; i++) {
    const current = scores[i]
    const next = scores[i + 1]
    
    // 检查是否有重复分数
    if (current === next) {
      errors.push(`存在重复的分数档次: ${current}分`)
    }
    
    // 检查分数间隔是否过大
    if (current - next > 10) {
      warnings.push(`分数档次间隔过大: ${current}分 到 ${next}分`)
    }
  }
  
  // 检查每个条件的格式
  entries.forEach(([score, condition]) => {
    const result = validateCondition(condition)
    if (!result.valid) {
      errors.push(`${score}分的条件格式错误: ${result.error}`)
    }
  })
  
  // 检查分数范围
  const minScore = Math.min(...scores)
  const maxScore = Math.max(...scores)
  
  if (maxScore > 100) {
    errors.push(`分数不能超过100分，当前最高: ${maxScore}分`)
  }
  
  if (minScore < 0) {
    errors.push(`分数不能小于0分，当前最低: ${minScore}分`)
  }
  
  return {
    valid: errors.length === 0,
    errors,
    warnings
  }
}

/**
 * 验证单个评分档次
 * @param {number} score - 分数
 * @param {string} condition - 条件
 * @returns {Object} { valid: boolean, error: string }
 */
export const validateEntry = (score, condition) => {
  // 验证分数
  const scoreNum = Number(score)
  if (isNaN(scoreNum)) {
    return { valid: false, error: '分数必须是数字' }
  }
  
  if (scoreNum < 0 || scoreNum > 100) {
    return { valid: false, error: '分数必须在0-100之间' }
  }
  
  // 验证条件
  return validateCondition(condition)
}

/**
 * 检查评分表的完整性
 * @param {Object} scoringTable - 评分表对象
 * @returns {Object} { complete: boolean, missing: Array }
 */
export const checkCompleteness = (scoringTable) => {
  const scores = Object.keys(scoringTable).map(Number)
  const missing = []
  
  // 检查关键分数档次
  const keyScores = [100, 95, 90, 85, 80, 78, 76, 74, 72, 70, 68, 66, 64, 62, 60]
  
  keyScores.forEach(score => {
    if (!scores.includes(score)) {
      missing.push(score)
    }
  })
  
  return {
    complete: missing.length === 0,
    missing
  }
}

/**
 * 建议下一个分数档次
 * @param {Object} scoringTable - 评分表对象
 * @returns {number} 建议的分数
 */
export const suggestNextScore = (scoringTable) => {
  if (!scoringTable || Object.keys(scoringTable).length === 0) {
    return 100 // 如果为空，建议从100分开始
  }
  
  const scores = Object.keys(scoringTable).map(Number).sort((a, b) => b - a)
  const minScore = Math.min(...scores)
  
  // 如果最小分数大于60，建议减5分
  if (minScore > 60) {
    return Math.max(minScore - 5, 60)
  }
  
  // 如果最小分数是60，建议减2分
  if (minScore === 60) {
    return 58
  }
  
  // 否则继续减2分
  return Math.max(minScore - 2, 0)
}
