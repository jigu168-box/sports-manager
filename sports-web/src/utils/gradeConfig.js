/**
 * 年级配置工具
 * 根据学校类型动态配置可用年级
 */

// 学校类型配置
export const SCHOOL_TYPES = {
  PRIMARY: 'primary',           // 小学
  MIDDLE: 'middle',            // 初中
  HIGH: 'high',                // 高中
  COMBINED: 'combined',        // 九年一贯制
  COMPLETE: 'complete'         // 完全中学（小学+初中+高中）
}

// 年级配置映射
export const GRADE_CONFIG = {
  [SCHOOL_TYPES.PRIMARY]: {
    name: '小学',
    grades: [
      { value: '一年级', label: '一年级', code: '11' },
      { value: '二年级', label: '二年级', code: '12' },
      { value: '三年级', label: '三年级', code: '13' },
      { value: '四年级', label: '四年级', code: '14' },
      { value: '五年级', label: '五年级', code: '15' },
      { value: '六年级', label: '六年级', code: '16' }
    ]
  },
  [SCHOOL_TYPES.MIDDLE]: {
    name: '初中',
    grades: [
      { value: '七年级', label: '七年级（初一）', code: '21' },
      { value: '八年级', label: '八年级（初二）', code: '22' },
      { value: '九年级', label: '九年级（初三）', code: '23' }
    ]
  },
  [SCHOOL_TYPES.HIGH]: {
    name: '高中',
    grades: [
      { value: '高一', label: '高一', code: '31' },
      { value: '高二', label: '高二', code: '32' },
      { value: '高三', label: '高三', code: '33' }
    ]
  },
  [SCHOOL_TYPES.COMBINED]: {
    name: '九年一贯制',
    grades: [
      { value: '一年级', label: '一年级', code: '11' },
      { value: '二年级', label: '二年级', code: '12' },
      { value: '三年级', label: '三年级', code: '13' },
      { value: '四年级', label: '四年级', code: '14' },
      { value: '五年级', label: '五年级', code: '15' },
      { value: '六年级', label: '六年级', code: '16' },
      { value: '七年级', label: '七年级（初一）', code: '21' },
      { value: '八年级', label: '八年级（初二）', code: '22' },
      { value: '九年级', label: '九年级（初三）', code: '23' }
    ]
  },
  [SCHOOL_TYPES.COMPLETE]: {
    name: '完全中学',
    grades: [
      { value: '一年级', label: '一年级', code: '11' },
      { value: '二年级', label: '二年级', code: '12' },
      { value: '三年级', label: '三年级', code: '13' },
      { value: '四年级', label: '四年级', code: '14' },
      { value: '五年级', label: '五年级', code: '15' },
      { value: '六年级', label: '六年级', code: '16' },
      { value: '七年级', label: '七年级（初一）', code: '21' },
      { value: '八年级', label: '八年级（初二）', code: '22' },
      { value: '九年级', label: '九年级（初三）', code: '23' },
      { value: '高一', label: '高一', code: '31' },
      { value: '高二', label: '高二', code: '32' },
      { value: '高三', label: '高三', code: '33' }
    ]
  }
}

/**
 * 根据学校类型获取可用年级列表
 * @param {string} schoolLevel - 学校类型
 * @returns {Array} 年级列表
 */
export const getAvailableGrades = (schoolLevel) => {
  const config = GRADE_CONFIG[schoolLevel]
  if (!config) {
    // 默认返回小学年级
    return GRADE_CONFIG[SCHOOL_TYPES.PRIMARY].grades
  }
  return config.grades
}

/**
 * 根据学校类型获取学校名称
 * @param {string} schoolLevel - 学校类型
 * @returns {string} 学校类型名称
 */
export const getSchoolTypeName = (schoolLevel) => {
  const config = GRADE_CONFIG[schoolLevel]
  return config ? config.name : '小学'
}

/**
 * 检查年级是否在指定学校类型中可用
 * @param {string} grade - 年级值
 * @param {string} schoolLevel - 学校类型
 * @returns {boolean} 是否可用
 */
export const isGradeAvailable = (grade, schoolLevel) => {
  const availableGrades = getAvailableGrades(schoolLevel)
  return availableGrades.some(g => g.value === grade)
}

/**
 * 获取年级的显示标签
 * @param {string} grade - 年级值
 * @param {string} schoolLevel - 学校类型
 * @returns {string} 显示标签
 */
export const getGradeLabel = (grade, schoolLevel) => {
  const availableGrades = getAvailableGrades(schoolLevel)
  const gradeConfig = availableGrades.find(g => g.value === grade)
  return gradeConfig ? gradeConfig.label : grade
}

/**
 * 获取年级编码
 * @param {string} grade - 年级值
 * @param {string} schoolLevel - 学校类型
 * @returns {string} 年级编码
 */
export const getGradeCode = (grade, schoolLevel) => {
  const availableGrades = getAvailableGrades(schoolLevel)
  const gradeConfig = availableGrades.find(g => g.value === grade)
  return gradeConfig ? gradeConfig.code : '11'
}

/**
 * 根据年级编码获取年级值
 * @param {string} code - 年级编码
 * @returns {string} 年级值
 */
export const getGradeByCode = (code) => {
  for (const schoolType in GRADE_CONFIG) {
    const grades = GRADE_CONFIG[schoolType].grades
    const grade = grades.find(g => g.code === code)
    if (grade) {
      return grade.value
    }
  }
  return '一年级' // 默认值
}

/**
 * 学校类型选项
 */
export const SCHOOL_TYPE_OPTIONS = [
  { value: SCHOOL_TYPES.PRIMARY, label: '小学' },
  { value: SCHOOL_TYPES.MIDDLE, label: '初中' },
  { value: SCHOOL_TYPES.HIGH, label: '高中' },
  { value: SCHOOL_TYPES.COMBINED, label: '九年一贯制' },
  { value: SCHOOL_TYPES.COMPLETE, label: '完全中学' }
]