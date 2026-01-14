// 年级学段映射和体测项目配置

// 学段定义
export const SCHOOL_STAGES = {
  PRIMARY: 'primary',     // 小学
  MIDDLE: 'middle',       // 初中
  HIGH: 'high'           // 高中
}

// 年级到学段的映射
export const GRADE_STAGE_MAPPING = {
  '一年级': SCHOOL_STAGES.PRIMARY,
  '二年级': SCHOOL_STAGES.PRIMARY,
  '三年级': SCHOOL_STAGES.PRIMARY,
  '四年级': SCHOOL_STAGES.PRIMARY,
  '五年级': SCHOOL_STAGES.PRIMARY,
  '六年级': SCHOOL_STAGES.PRIMARY,
  '七年级': SCHOOL_STAGES.MIDDLE,
  '八年级': SCHOOL_STAGES.MIDDLE,
  '九年级': SCHOOL_STAGES.MIDDLE,
  '高一': SCHOOL_STAGES.HIGH,
  '高二': SCHOOL_STAGES.HIGH,
  '高三': SCHOOL_STAGES.HIGH
}

// 体测项目定义
export const TEST_ITEMS = {
  // 通用项目
  height: { code: 'height', name: '身高', unit: 'cm', type: 'measurement' },
  weight: { code: 'weight', name: '体重', unit: 'kg', type: 'measurement' },
  vitalCapacity: { code: 'vitalCapacity', name: '肺活量', unit: 'ml', type: 'measurement' },
  
  // 小学项目
  run50m: { code: 'run50m', name: '50米跑', unit: '秒', type: 'time' },
  sitAndReach: { code: 'sitAndReach', name: '坐位体前屈', unit: 'cm', type: 'measurement' },
  ropeSkipping: { code: 'ropeSkipping', name: '一分钟跳绳', unit: '次', type: 'count' },
  sitUps: { code: 'sitUps', name: '一分钟仰卧起坐', unit: '次', type: 'count' },
  run50m8x: { code: 'run50m8x', name: '50米×8往返跑', unit: '秒', type: 'time' },
  
  // 中学项目
  standingLongJump: { code: 'standingLongJump', name: '立定跳远', unit: 'cm', type: 'measurement' },
  run800m: { code: 'run800m', name: '800米跑', unit: '分:秒', type: 'time' },
  run1000m: { code: 'run1000m', name: '1000米跑', unit: '分:秒', type: 'time' },
  pullUps: { code: 'pullUps', name: '引体向上', unit: '次', type: 'count' }
}

// 按学段和性别配置体测项目
export const STAGE_TEST_ITEMS = {
  [SCHOOL_STAGES.PRIMARY]: {
    common: ['height', 'weight', 'vitalCapacity'],
    male: ['run50m', 'sitAndReach', 'ropeSkipping', 'sitUps', 'run50m8x'],
    female: ['run50m', 'sitAndReach', 'ropeSkipping', 'sitUps', 'run50m8x']
  },
  [SCHOOL_STAGES.MIDDLE]: {
    common: ['height', 'weight', 'vitalCapacity'],
    male: ['run50m', 'standingLongJump', 'sitAndReach', 'run1000m', 'pullUps'],
    female: ['run50m', 'standingLongJump', 'sitAndReach', 'run800m', 'sitUps']
  },
  [SCHOOL_STAGES.HIGH]: {
    common: ['height', 'weight', 'vitalCapacity'],
    male: ['run50m', 'standingLongJump', 'sitAndReach', 'run1000m', 'pullUps'],
    female: ['run50m', 'standingLongJump', 'sitAndReach', 'run800m', 'sitUps']
  }
}

/**
 * 根据年级获取学段
 * @param {string} grade - 年级
 * @returns {string} 学段
 */
export const getStageByGrade = (grade) => {
  return GRADE_STAGE_MAPPING[grade] || SCHOOL_STAGES.PRIMARY
}

/**
 * 根据年级和性别获取体测项目
 * @param {string} grade - 年级
 * @param {string} gender - 性别 ('male' | 'female' | '男' | '女')
 * @returns {Array} 体测项目列表
 */
export const getTestItemsForGrade = (grade, gender) => {
  const stage = getStageByGrade(grade)
  const stageItems = STAGE_TEST_ITEMS[stage]
  
  if (!stageItems) {
    return []
  }
  
  // 标准化性别参数
  const normalizedGender = gender === '男' || gender === 'male' ? 'male' : 'female'
  
  // 获取通用项目和性别特定项目
  const commonItems = stageItems.common || []
  const genderItems = stageItems[normalizedGender] || []
  
  // 合并项目代码
  const itemCodes = [...commonItems, ...genderItems]
  
  // 返回完整的项目信息
  return itemCodes.map(code => TEST_ITEMS[code]).filter(Boolean)
}

/**
 * 获取所有可用的体测项目
 * @returns {Array} 所有体测项目列表
 */
export const getAllTestItems = () => {
  return Object.values(TEST_ITEMS)
}

/**
 * 根据项目代码获取项目信息
 * @param {string} code - 项目代码
 * @returns {Object|null} 项目信息
 */
export const getTestItemByCode = (code) => {
  return TEST_ITEMS[code] || null
}

/**
 * 检查项目是否适用于指定年级和性别
 * @param {string} itemCode - 项目代码
 * @param {string} grade - 年级
 * @param {string} gender - 性别
 * @returns {boolean} 是否适用
 */
export const isItemApplicable = (itemCode, grade, gender) => {
  const applicableItems = getTestItemsForGrade(grade, gender)
  return applicableItems.some(item => item.code === itemCode)
}