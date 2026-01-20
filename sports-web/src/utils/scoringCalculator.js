// 项目权重配置（根据国家标准2014年修订版）
const ITEM_WEIGHTS = {
  // 小学1-2年级（5项）
  '一年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.30,
    'ropeSkipping': 0.20
  },
  '二年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.30,
    'ropeSkipping': 0.20
  },

  // 小学3-4年级（6项）
  '三年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.20,
    'ropeSkipping': 0.20,
    'sitUps': 0.10
  },
  '四年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.20,
    'ropeSkipping': 0.20,
    'sitUps': 0.10
  },

  // 小学5-6年级（7项）
  '五年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.10,
    'ropeSkipping': 0.10,
    'sitUps': 0.20,
    'run50m8x': 0.10
  },
  '六年级': {
    'bmi': 0.15,
    'vitalCapacity': 0.15,
    'run50m': 0.20,
    'sitAndReach': 0.10,
    'ropeSkipping': 0.10,
    'sitUps': 0.20,
    'run50m8x': 0.10
  },

  // 初中、高中、大学（7项）
  '初一': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  },
  '初二': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  },
  '初三': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  },
  '高一': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  },
  '高二': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  },
  '高三': {
    'male': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'pullUps': 0.10,
      'run1000m': 0.20
    },
    'female': {
      'bmi': 0.15,
      'vitalCapacity': 0.15,
      'run50m': 0.20,
      'sitAndReach': 0.10,
      'standingLongJump': 0.10,
      'sitUps': 0.10,
      'run800m': 0.20
    }
  }
}

/**
 * 获取项目权重
 * @param {string} grade - 年级
 * @param {string} gender - 性别 ('male' 或 'female')
 * @returns {object} 权重配置对象
 */
function getItemWeights(grade, gender) {
  const weights = ITEM_WEIGHTS[grade]
  if (!weights) return null

  // 小学1-6年级不区分性别
  if (weights.male || weights.female) {
    return weights[gender] || null
  }

  return weights
}

/**
 * 体测成绩评分计算工具
 * 根据国家学生体质健康标准计算得分和等级
 */

// 年级映射到数字（用于查询评分标准）
const GRADE_MAP = {
  '一年级': 1, '二年级': 2, '三年级': 3, '四年级': 4, '五年级': 5, '六年级': 6,
  '初一': 7, '初二': 8, '初三': 9,
  '高一': 10, '高二': 11, '高三': 12,
  '大一': 13, '大二': 14, '大三': 15, '大四': 16
}

// 测试项目代码映射
const ITEM_CODE_MAP = {
  'height': 'height_weight',  // 身高体重合并为BMI
  'weight': 'height_weight',
  'vitalCapacity': 'vital_capacity',
  'run50m': 'run_50m',
  'run800m': 'run_800m',
  'run1000m': 'run_1000m',
  'sitAndReach': 'sit_and_reach',
  'standingLongJump': 'standing_long_jump',
  'pullUps': 'pull_up',
  'ropeSkipping': 'skip_rope',
  'sitUps': 'sit_up'
}

/**
 * 计算BMI
 * 身高和体重保留一位小数以确保精确度
 */
function calculateBMI(height, weight) {
  if (!height || !weight) return null
  // 确保身高和体重保留一位小数
  const h = parseFloat(height.toFixed(1))
  const w = parseFloat(weight.toFixed(1))
  // BMI = 体重(kg) / 身高(m)²，保留一位小数
  const bmi = w / Math.pow(h / 100, 2)
  return parseFloat(bmi.toFixed(1))
}

/**
 * 将时间字符串转换为分.秒格式的小数
 * @param {string} timeStr - 时间字符串，如 "1'30\"", "1′36"
 * @returns {number|null} - 分.秒格式的小数，如 1.30
 */
function parseTimeToDecimal(timeStr) {
  if (!timeStr || typeof timeStr !== 'string') {
    return null
  }

  let str = timeStr.trim()
    .replace(/[′']/g, "'")
    .replace(/[″""]/g, '')
    .replace(/''/g, '')

  // 检查是否包含分钟符号
  if (str.includes("'")) {
    const parts = str.split("'")
    if (parts.length >= 2) {
      const minutes = parseInt(parts[0]) || 0
      const secondsStr = parts[1].replace(/\D/g, '')
      const seconds = parseInt(secondsStr) || 0
      // 返回分.秒格式 (1分30秒 = 1.30)
      return parseFloat(`${minutes}.${seconds.toString().padStart(2, '0')}`)
    }
  }

  // 尝试直接解析为浮点数
  const parsed = parseFloat(str)
  return isNaN(parsed) ? null : parsed
}

/**
 * 检查是否是时间格式（包含分秒符号）
 */
function isTimeFormat(valueStr) {
  if (typeof valueStr !== 'string') return false
  return /['′'"""'']/.test(valueStr)
}

/**
 * 阶梯式评分 - 根据评分表查找对应分数
 * @param {number} value - 成绩值
 * @param {object} scoringTable - 评分表 {100: 2900, 95: 2800, ...} 或 {100: '14.4~21.4', 80: '≤14.3;21.5~24.1', 60: '≥24.2'}
 * @param {boolean} isReverse - 是否反向评分（跑步类项目）
 * @returns {number} 得分
 */
function getScoreFromTable(value, scoringTable, isReverse = false) {
  if (!scoringTable || typeof scoringTable !== 'object') {
    console.warn('评分表格式错误:', scoringTable)
    return 70 // 默认分数
  }

  // 按分数从高到低排序
  const sortedScores = Object.keys(scoringTable)
    .map(Number)
    .sort((a, b) => b - a)

  if (sortedScores.length === 0) {
    console.warn('评分表为空')
    return 70
  }

  // 检查是否是BMI类型的范围格式
  const firstValue = String(scoringTable[sortedScores[0]])
  const isRangeFormat = firstValue.includes('~') || firstValue.includes('≤') || firstValue.includes('≥') || firstValue.includes(';')
  const isTimeFormatTable = isTimeFormat(firstValue)

  if (isRangeFormat) {
    // BMI类型：处理范围和比较符号
    for (const score of sortedScores) {
      const criterion = String(scoringTable[score])

      // 处理多个条件（用分号分隔，如"≤13.4;18.2~20.3"）
      const conditions = criterion.split(';')

      for (const cond of conditions) {
        const trimmedCond = cond.trim()

        // 处理范围格式 "14.4~21.4"
        if (trimmedCond.includes('~')) {
          const [minVal, maxVal] = trimmedCond.split('~').map(parseFloat)
          if (value >= minVal && value <= maxVal) {
            return score
          }
        }
        // 处理小于等于 "≤14.3"
        else if (trimmedCond.includes('≤')) {
          const threshold = parseFloat(trimmedCond.replace('≤', ''))
          if (value <= threshold) {
            return score
          }
        }
        // 处理大于等于 "≥24.2"
        else if (trimmedCond.includes('≥')) {
          const threshold = parseFloat(trimmedCond.replace('≥', ''))
          if (value >= threshold) {
            return score
          }
        }
      }
    }

    // 如果没有匹配，返回最低分
    return sortedScores[sortedScores.length - 1]
  } else if (isTimeFormatTable) {
    // 时间格式：将评分表中的 1'30" 格式转换为 1.30 进行比较
    if (isReverse) {
      // 反向评分（跑步）：成绩越小越好
      for (const score of sortedScores) {
        const threshold = parseTimeToDecimal(String(scoringTable[score]))
        if (threshold !== null && value <= threshold) {
          return score
        }
      }
    } else {
      // 正向评分：成绩越大越好
      for (const score of sortedScores) {
        const threshold = parseTimeToDecimal(String(scoringTable[score]))
        if (threshold !== null && value >= threshold) {
          return score
        }
      }
    }

    // 如果没有匹配到任何档位，返回最低分
    return sortedScores[sortedScores.length - 1]
  } else {
    // 普通数值格式
    if (isReverse) {
      // 反向评分（跑步）：成绩越小越好
      for (const score of sortedScores) {
        const threshold = parseFloat(scoringTable[score])
        if (value <= threshold) {
          return score
        }
      }
    } else {
      // 正向评分：成绩越大越好
      for (const score of sortedScores) {
        const threshold = parseFloat(scoringTable[score])
        if (value >= threshold) {
          return score
        }
      }
    }

    // 如果没有匹配到任何档位，返回最低分
    return sortedScores[sortedScores.length - 1]
  }
}

/**
 * 根据分数计算等级
 */
function calculateGrade(score) {
  if (score === null || score === undefined) return null
  if (score >= 90) return '优秀'
  if (score >= 75) return '良好'
  if (score >= 60) return '及格'
  return '不及格'
}

/**
 * 计算单项得分和等级
 * @param {string} itemCode - 项目代码
 * @param {number} value - 成绩值
 * @param {string} grade - 年级
 * @param {string} gender - 性别 ('male' 或 'female')
 * @param {object} testItems - 所有测试成绩（用于BMI计算）
 * @param {object} scoringStandards - 评分标准数据（从API获取）
 * @returns {object} {score, grade}
 */
export function calculateItemScore(itemCode, value, grade, gender, testItems = {}, scoringStandards = null) {
  if (!value && itemCode !== 'height' && itemCode !== 'weight') {
    return { score: null, grade: null }
  }

  // 特殊处理BMI
  if (itemCode === 'height' || itemCode === 'weight') {
    const height = testItems.height
    const weight = testItems.weight
    if (!height || !weight) {
      return { score: null, grade: null }
    }
    const bmi = calculateBMI(height, weight)

    // 使用BMI评分标准
    if (scoringStandards && scoringStandards['bmi']) {
      const scoringTable = scoringStandards['bmi'].scoringTable
      if (scoringTable) {
        const score = getScoreFromTable(bmi, scoringTable, false)
        return { score: Math.round(score), grade: calculateGrade(score) }
      }
    }

    // 简化算法（如果没有评分表）
    let score = 70
    if (bmi >= 18.5 && bmi <= 23.9) score = 85
    return { score, grade: calculateGrade(score) }
  }

  // 映射前端字段名到数据库字段名
  const dbItemCode = mapItemCodeToDb(itemCode)

  // 如果有评分标准数据，使用阶梯式评分
  if (scoringStandards && scoringStandards[dbItemCode]) {
    const standard = scoringStandards[dbItemCode]
    const scoringTable = standard.scoringTable

    if (scoringTable) {
      // 判断是否为反向评分（跑步类项目）
      const isReverse = isReverseScoring(dbItemCode)
      const score = getScoreFromTable(value, scoringTable, isReverse)
      return { score: Math.round(score), grade: calculateGrade(score) }
    }
  }

  // 如果没有评分标准，使用简化算法
  return calculateItemScoreSimple(itemCode, value)
}

/**
 * 映射前端项目代码到数据库项目代码
 */
function mapItemCodeToDb(itemCode) {
  const mapping = {
    'vitalCapacity': 'vital_capacity',
    'run50m': 'run_50m',
    'run800m': 'run_800m',
    'run1000m': 'run_1000m',
    'sitAndReach': 'sit_and_reach',
    'standingLongJump': 'standing_long_jump',
    'pullUps': 'pull_up',
    'ropeSkipping': 'skip_rope',
    'sitUps': 'sit_up',
    'run50m8x': 'run_50m8x'  // 修正：数据库中是 run_50m8x 而非 run_50m_8x
  }
  return mapping[itemCode] || itemCode
}

/**
 * 判断是否为反向评分项目（数值越小越好）
 */
function isReverseScoring(itemCode) {
  const reverseItems = ['run_50m', 'run_800m', 'run_1000m', 'run_50m_8x', 'run_50m8x']
  return reverseItems.includes(itemCode)
}

/**
 * 简化的评分算法（当没有标准数据时使用）
 */
function calculateItemScoreSimple(itemCode, value) {
  let score = 70 // 默认分数

  switch (itemCode) {
    case 'vitalCapacity':
      score = Math.min(100, Math.max(60, value / 20))
      break
    case 'run50m':
      score = Math.min(100, Math.max(60, 100 - (value - 7) * 5))
      break
    case 'sitAndReach':
      score = Math.min(100, Math.max(60, 70 + value))
      break
    case 'ropeSkipping':
      score = Math.min(100, Math.max(60, value * 0.7))
      break
    case 'standingLongJump':
      score = Math.min(100, Math.max(60, value * 0.5))
      break
    default:
      score = 70
  }

  return { score: Math.round(score), grade: calculateGrade(score) }
}

/**
 * 计算标准分（所有项目的加权平均分）
 * @param {object} testItems - 测试成绩对象
 * @param {string} grade - 年级
 * @param {string} gender - 性别
 * @param {object} scoringStandards - 评分标准数据
 * @returns {number} 标准分
 */
export function calculateStandardScore(testItems, grade, gender, scoringStandards = null) {
  if (!testItems || Object.keys(testItems).length === 0) {
    return 0
  }

  // 获取权重配置
  const weights = getItemWeights(grade, gender)
  if (!weights) {
    console.warn('未找到权重配置，使用简单平均')
    // 降级到简单平均
    return calculateStandardScoreSimple(testItems, grade, gender, scoringStandards)
  }

  let weightedSum = 0
  let totalWeight = 0

  // 计算每个项目的加权得分
  Object.keys(testItems).forEach(itemCode => {
    const value = testItems[itemCode]
    if (value !== null && value !== undefined && itemCode !== 'height' && itemCode !== 'weight') {
      const result = calculateItemScore(itemCode, value, grade, gender, testItems, scoringStandards)
      if (result.score !== null) {
        const weight = weights[itemCode] || 0
        if (weight > 0) {
          weightedSum += result.score * weight
          totalWeight += weight
        }
      }
    }
  })

  // 计算BMI得分
  if (testItems.height && testItems.weight) {
    const bmiResult = calculateItemScore('height', testItems.height, grade, gender, testItems, scoringStandards)
    if (bmiResult.score !== null) {
      const weight = weights['bmi'] || 0
      if (weight > 0) {
        weightedSum += bmiResult.score * weight
        totalWeight += weight
      }
    }
  }

  // 标准分 = 加权和 / 实际权重总和
  // 这样可以处理缺测项目的情况
  return totalWeight > 0 ? Math.round(weightedSum / totalWeight * 10) / 10 : 0
}

/**
 * 计算标准分（简单平均，降级方案）
 */
function calculateStandardScoreSimple(testItems, grade, gender, scoringStandards = null) {
  let totalScore = 0
  let count = 0

  // 计算每个项目的得分
  Object.keys(testItems).forEach(itemCode => {
    const value = testItems[itemCode]
    if (value !== null && value !== undefined && itemCode !== 'height' && itemCode !== 'weight') {
      const result = calculateItemScore(itemCode, value, grade, gender, testItems, scoringStandards)
      if (result.score !== null) {
        totalScore += result.score
        count++
      }
    }
  })

  // 计算BMI得分
  if (testItems.height && testItems.weight) {
    const bmiResult = calculateItemScore('height', testItems.height, grade, gender, testItems, scoringStandards)
    if (bmiResult.score !== null) {
      totalScore += bmiResult.score
      count++
    }
  }

  return count > 0 ? Math.round(totalScore / count * 10) / 10 : 0
}

// 加分指标评分表（国家标准2014年修订版）
// 注意：表中的数值是"满分后额外的成绩"，不是绝对成绩
// 例如：跳绳满分150次，表中"20: 40"表示满分后多跳40次可获得20分加分（即实际跳190次）
const BONUS_SCORE_TABLES = {
  // 小学男生一分钟跳绳加分表（表2-1）- 满分后额外次数
  primary_male_ropeSkipping: {
    20: 40, 19: 38, 18: 36, 17: 34, 16: 32, 15: 30, 14: 28, 13: 26, 12: 24, 11: 22,
    10: 20, 9: 18, 8: 16, 7: 14, 6: 12, 5: 10, 4: 8, 3: 6, 2: 4, 1: 2
  },
  // 小学女生一分钟跳绳加分表（表2-2）- 满分后额外次数
  primary_female_ropeSkipping: {
    20: 40, 19: 38, 18: 36, 17: 34, 16: 32, 15: 30, 14: 28, 13: 26, 12: 24, 11: 22,
    10: 20, 9: 18, 8: 16, 7: 14, 6: 12, 5: 10, 4: 8, 3: 6, 2: 4, 1: 2
  },
  // 男生引体向上加分表（表2-3）- 满分后额外次数
  male_pullUps: {
    10: 10, 9: 9, 8: 8, 7: 7, 6: 6, 5: 5, 4: 4, 3: 3, 2: 2, 1: 1
  },
  // 女生一分钟仰卧起坐加分表（表2-4）- 满分后额外次数
  female_sitUps: {
    10: 13, 9: 12, 8: 11, 7: 10, 6: 9, 5: 8, 4: 7, 3: 6, 2: 4, 1: 2
  },
  // 男生1000米跑加分表（表2-5）- 满分后快的秒数（负数表示更快）
  male_run1000m: {
    10: 35, 9: 32, 8: 29, 7: 26, 6: 23, 5: 20, 4: 16, 3: 12, 2: 8, 1: 4
  },
  // 女生800米跑加分表（表2-6）- 满分后快的秒数（负数表示更快）
  female_run800m: {
    10: 50, 9: 45, 8: 40, 7: 35, 6: 30, 5: 25, 4: 20, 3: 15, 2: 10, 1: 5
  }
}

/**
 * 根据加分表查找对应的加分值
 * @param {number} extraValue - 超过满分的额外成绩（次数或秒数）
 * @param {object} table - 加分表
 * @returns {number} 加分值
 */
function lookupBonusScore(extraValue, table) {
  if (extraValue <= 0 || !table) return 0

  // 从高到低遍历加分档位
  const sortedKeys = Object.keys(table).map(Number).sort((a, b) => b - a)

  for (const bonusPoint of sortedKeys) {
    const threshold = table[bonusPoint]
    // 额外成绩 >= 阈值时获得对应加分
    if (extraValue >= threshold) {
      return bonusPoint
    }
  }

  return 0
}

/**
 * 计算加分（附加分）
 * 根据国家标准2014年修订版第6条和加分指标评分表：
 * - 小学：1分钟跳绳，加分幅度为20分
 * - 初中、高中、大学：
 *   - 男生：引体向上和1000米跑，各指标加分幅度均为10分
 *   - 女生：1分钟仰卧起坐和800米跑，各指标加分幅度均为10分
 * - 附加分满分为20分
 * 
 * 加分规则：
 * 1. 单项得分必须达到100分（满分）
 * 2. 计算超过满分成绩的额外次数/秒数
 * 3. 根据额外成绩查加分表获得加分值
 * 
 * @param {object} testItems - 测试成绩对象
 * @param {string} grade - 年级
 * @param {string} gender - 性别
 * @param {object} itemScores - 各项目得分（从calculateAllScores传入）
 * @param {object} scoringStandards - 评分标准（用于获取满分成绩）
 * @returns {number} 加分
 */
export function calculateBonusScore(testItems, grade, gender, itemScores = {}, scoringStandards = null) {
  let bonusScore = 0

  console.log('=== 加分计算开始 ===')
  console.log('年级:', grade)
  console.log('性别:', gender)
  console.log('测试成绩:', testItems)
  console.log('项目得分:', itemScores)
  console.log('评分标准:', scoringStandards)

  // 判断学段
  const primaryGrades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
  const isPrimary = primaryGrades.includes(grade)

  console.log('是否小学:', isPrimary)

  if (isPrimary) {
    // 小学：1分钟跳绳，加分幅度为20分
    console.log('检查跳绳加分...')
    console.log('跳绳得分:', itemScores['ropeSkipping'])

    if (itemScores['ropeSkipping'] && itemScores['ropeSkipping'].score >= 100) {
      const actualValue = testItems.ropeSkipping
      console.log('跳绳实际成绩:', actualValue)

      // 获取满分成绩（从评分表中获取100分对应的成绩）
      let excellentValue = null
      if (scoringStandards && scoringStandards['skip_rope']) {
        const scoringTable = scoringStandards['skip_rope'].scoringTable
        if (scoringTable && scoringTable['100']) {
          excellentValue = parseFloat(scoringTable['100'])
          console.log('跳绳满分标准:', excellentValue)
        }
      } else {
        console.log('警告：没有找到跳绳评分标准')
        console.log('scoringStandards keys:', scoringStandards ? Object.keys(scoringStandards) : 'null')
      }

      // 如果有满分标准，计算超过满分的额外次数
      if (excellentValue && actualValue > excellentValue) {
        const extraValue = actualValue - excellentValue
        console.log('额外次数:', extraValue)
        const tableKey = gender === 'male' ? 'primary_male_ropeSkipping' : 'primary_female_ropeSkipping'
        bonusScore = lookupBonusScore(extraValue, BONUS_SCORE_TABLES[tableKey])
        console.log('查表结果加分:', bonusScore)
      } else {
        console.log('不满足加分条件: excellentValue=', excellentValue, 'actualValue=', actualValue)
      }
    } else {
      console.log('跳绳未达到100分，不加分')
    }
  } else {
    // 初中、高中、大学
    if (gender === 'male') {
      // 男生：引体向上和1000米跑，各加10分

      // 引体向上
      if (itemScores['pullUps'] && itemScores['pullUps'].score >= 100) {
        const actualValue = testItems.pullUps
        let excellentValue = null
        if (scoringStandards && scoringStandards['pull_up']) {
          const scoringTable = scoringStandards['pull_up'].scoringTable
          if (scoringTable && scoringTable['100']) {
            excellentValue = parseFloat(scoringTable['100'])
          }
        }

        if (excellentValue && actualValue > excellentValue) {
          const extraValue = actualValue - excellentValue
          bonusScore += lookupBonusScore(extraValue, BONUS_SCORE_TABLES.male_pullUps)
        }
      }

      // 1000米跑
      if (itemScores['run1000m'] && itemScores['run1000m'].score >= 100) {
        const actualValue = testItems.run1000m
        let excellentValue = null
        if (scoringStandards && scoringStandards['run_1000m']) {
          const scoringTable = scoringStandards['run_1000m'].scoringTable
          if (scoringTable && scoringTable['100']) {
            excellentValue = parseFloat(scoringTable['100'])
          }
        }

        // 跑步是反向的：实际成绩 < 满分成绩时，计算快了多少秒
        if (excellentValue && actualValue < excellentValue) {
          const extraValue = excellentValue - actualValue
          bonusScore += lookupBonusScore(extraValue, BONUS_SCORE_TABLES.male_run1000m)
        }
      }
    } else {
      // 女生：1分钟仰卧起坐和800米跑，各加10分

      // 一分钟仰卧起坐
      if (itemScores['sitUps'] && itemScores['sitUps'].score >= 100) {
        const actualValue = testItems.sitUps
        let excellentValue = null
        if (scoringStandards && scoringStandards['sit_up']) {
          const scoringTable = scoringStandards['sit_up'].scoringTable
          if (scoringTable && scoringTable['100']) {
            excellentValue = parseFloat(scoringTable['100'])
          }
        }

        if (excellentValue && actualValue > excellentValue) {
          const extraValue = actualValue - excellentValue
          bonusScore += lookupBonusScore(extraValue, BONUS_SCORE_TABLES.female_sitUps)
        }
      }

      // 800米跑
      if (itemScores['run800m'] && itemScores['run800m'].score >= 100) {
        const actualValue = testItems.run800m
        let excellentValue = null
        if (scoringStandards && scoringStandards['run_800m']) {
          const scoringTable = scoringStandards['run_800m'].scoringTable
          if (scoringTable && scoringTable['100']) {
            excellentValue = parseFloat(scoringTable['100'])
          }
        }

        // 跑步是反向的：实际成绩 < 满分成绩时，计算快了多少秒
        if (excellentValue && actualValue < excellentValue) {
          const extraValue = excellentValue - actualValue
          bonusScore += lookupBonusScore(extraValue, BONUS_SCORE_TABLES.female_run800m)
        }
      }
    }
  }

  // 附加分满分为20分
  const finalBonus = Math.min(20, bonusScore)
  console.log('最终加分:', finalBonus)
  console.log('=== 加分计算结束 ===')
  return finalBonus
}

/**
 * 计算学年总分（标准分 + 加分）
 * @param {number} standardScore - 标准分
 * @param {number} bonusScore - 加分
 * @returns {number} 学年总分（最高120分）
 */
export function calculateTotalScore(standardScore, bonusScore) {
  // 学年总分 = 标准分 + 加分，最高120分（标准分100 + 加分20）
  return Math.min(120, standardScore + bonusScore)
}

/**
 * 计算所有成绩信息
 * @param {object} testItems - 测试成绩对象
 * @param {string} grade - 年级
 * @param {string} gender - 性别
 * @param {object} scoringStandards - 评分标准数据
 * @returns {object} 包含所有计算结果的对象
 */
export function calculateAllScores(testItems, grade, gender, scoringStandards = null) {
  // 先计算每个项目的得分和等级
  const itemScores = {}
  Object.keys(testItems).forEach(itemCode => {
    if (itemCode !== 'height' && itemCode !== 'weight') {
      const value = testItems[itemCode]
      if (value !== null && value !== undefined) {
        itemScores[itemCode] = calculateItemScore(itemCode, value, grade, gender, testItems, scoringStandards)
      }
    }
  })

  // 计算BMI
  if (testItems.height && testItems.weight) {
    itemScores['bmi'] = calculateItemScore('height', testItems.height, grade, gender, testItems, scoringStandards)
  }

  // 计算标准分（需要itemScores来计算）
  const standardScore = calculateStandardScore(testItems, grade, gender, scoringStandards)

  // 计算加分（需要itemScores来判断哪些项目达到100分，需要scoringStandards来获取满分成绩）
  const bonusScore = calculateBonusScore(testItems, grade, gender, itemScores, scoringStandards)

  // 计算学年总分
  const totalScore = calculateTotalScore(standardScore, bonusScore)

  return {
    standardScore,
    bonusScore,
    totalScore,
    itemScores,
    overallGrade: calculateGrade(totalScore)
  }
}
