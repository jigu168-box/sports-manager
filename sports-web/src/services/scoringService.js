/**
 * 评分标准服务
 * 从后端API获取评分标准数据
 */
import api from './api'

/**
 * 获取评分标准数据
 * @param {string} grade - 年级
 * @param {string} gender - 性别
 * @returns {Promise<object>} 评分标准数据
 */
export const getScoringStandards = async (grade, gender) => {
  try {
    // 转换年级格式：三年级 -> 小学三年级
    let fullGrade = grade
    const primaryGrades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
    const middleGrades = ['初一', '初二', '初三']
    const highGrades = ['高一', '高二', '高三']
    
    if (primaryGrades.includes(grade)) {
      fullGrade = `小学${grade}`
    } else if (middleGrades.includes(grade)) {
      fullGrade = `初中${grade}`
    } else if (highGrades.includes(grade)) {
      fullGrade = `高中${grade}`
    }
    
    console.log('查询评分标准:', { 原始年级: grade, 转换后年级: fullGrade, 性别: gender })
    
    const response = await api.get('/national-standards/items', {
      params: {
        grade: fullGrade,
        gender: gender === 'male' ? '男' : '女'
      }
    })
    
    console.log('API响应:', response.data)
    
    if (response.data.success) {
      // 将数组转换为对象，方便查询
      const standards = {}
      response.data.data.items.forEach(item => {
        standards[item.item_code] = {
          itemName: item.item_name,
          scoringTable: item.scoring_table
        }
      })
      console.log('转换后的评分标准:', standards)
      return standards
    }
    
    return {}
  } catch (error) {
    console.error('获取评分标准失败:', error)
    return {}
  }
}

/**
 * 获取所有年级和性别的评分标准（缓存用）
 * @returns {Promise<object>} 所有评分标准
 */
export const getAllScoringStandards = async () => {
  try {
    const response = await api.get('/national-standards/items')
    
    if (response.data.success) {
      // 按年级和性别组织数据
      const allStandards = {}
      response.data.data.items.forEach(item => {
        const key = `${item.grade}_${item.gender}`
        if (!allStandards[key]) {
          allStandards[key] = {}
        }
        allStandards[key][item.item_code] = {
          itemName: item.item_name,
          scoringTable: item.scoring_table
        }
      })
      return allStandards
    }
    
    return {}
  } catch (error) {
    console.error('获取所有评分标准失败:', error)
    return {}
  }
}
