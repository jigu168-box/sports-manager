/**
 * 国家标准API服务
 */

import api from '../../../services/api'

/**
 * 获取激活版本
 */
export const getActiveVersion = async () => {
  try {
    const response = await api.get('/national-standards/versions/active')
    if (response.data.success) {
      return response.data.data
    }
    throw new Error(response.data.message || '获取激活版本失败')
  } catch (error) {
    console.error('获取激活版本失败:', error)
    throw error
  }
}

/**
 * 获取所有版本列表
 */
export const getVersions = async () => {
  try {
    const response = await api.get('/national-standards/versions')
    if (response.data.success) {
      return response.data.data.versions
    }
    throw new Error(response.data.message || '获取版本列表失败')
  } catch (error) {
    console.error('获取版本列表失败:', error)
    throw error
  }
}

/**
 * 获取标准列表
 * @param {Object} params - 查询参数
 * @param {number} params.versionId - 版本ID
 * @param {string} params.grade - 年级
 * @param {string} params.gender - 性别
 */
export const getStandards = async ({ versionId, grade, gender }) => {
  try {
    const response = await api.get('/national-standards/items', {
      params: {
        version_id: versionId,
        grade,
        gender
      }
    })
    
    if (response.data.success) {
      return response.data.data.items
    }
    throw new Error(response.data.message || '获取标准列表失败')
  } catch (error) {
    console.error('获取标准列表失败:', error)
    throw error
  }
}

/**
 * 获取单个标准详情
 * @param {number} itemId - 项目ID
 */
export const getStandard = async (itemId) => {
  try {
    const response = await api.get(`/national-standards/items/${itemId}`)
    if (response.data.success) {
      return response.data.data
    }
    throw new Error(response.data.message || '获取标准详情失败')
  } catch (error) {
    console.error('获取标准详情失败:', error)
    throw error
  }
}

/**
 * 更新标准
 * @param {number} itemId - 项目ID
 * @param {Object} data - 更新数据
 */
export const updateStandard = async (itemId, data) => {
  try {
    const response = await api.put(`/national-standards/items/${itemId}`, data)
    if (response.data.success) {
      return response.data.data
    }
    throw new Error(response.data.message || '更新标准失败')
  } catch (error) {
    console.error('更新标准失败:', error)
    throw error
  }
}

/**
 * 获取统计信息
 * @param {number} versionId - 版本ID
 */
export const getStatistics = async (versionId) => {
  try {
    const response = await api.get('/national-standards/statistics', {
      params: { version_id: versionId }
    })
    
    if (response.data.success) {
      const stats = response.data.data.statistics
      
      // 转换统计数据格式
      const byGrade = {}
      Object.entries(stats).forEach(([grade, data]) => {
        byGrade[grade] = {
          total: data.total,
          male: data.male,
          female: data.female
        }
      })
      
      // 计算总数
      const total = Object.values(byGrade).reduce((sum, item) => sum + item.total, 0)
      
      return {
        total,
        byGrade
      }
    }
    throw new Error(response.data.message || '获取统计信息失败')
  } catch (error) {
    console.error('获取统计信息失败:', error)
    throw error
  }
}
