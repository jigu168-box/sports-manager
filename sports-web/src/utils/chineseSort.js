/**
 * 汉字数字排序工具
 */

// 汉字数字映射
const CHINESE_NUMBER_MAP = {
  '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
  '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
  '十一': 11, '十二': 12
};

// 年级顺序映射
const GRADE_ORDER = {
  '一年级': 1, '二年级': 2, '三年级': 3, '四年级': 4, '五年级': 5, '六年级': 6,
  '初一': 7, '初二': 8, '初三': 9,
  '高一': 10, '高二': 11, '高三': 12,
  '七年级': 7, '八年级': 8, '九年级': 9,
  '大一': 13, '大二': 14, '大三': 15, '大四': 16
};

/**
 * 提取字符串中的汉字数字并转换为阿拉伯数字
 */
export const extractChineseNumber = (str) => {
  if (!str) return 0;
  
  // 直接匹配年级
  if (GRADE_ORDER[str]) {
    return GRADE_ORDER[str];
  }
  
  // 匹配汉字数字
  for (const [chinese, number] of Object.entries(CHINESE_NUMBER_MAP)) {
    if (str.includes(chinese)) {
      return number;
    }
  }
  
  // 尝试提取阿拉伯数字
  const match = str.match(/\d+/);
  if (match) {
    return parseInt(match[0]);
  }
  
  return 0;
};

/**
 * 年级排序比较函数
 */
export const compareGrade = (a, b) => {
  const numA = extractChineseNumber(a);
  const numB = extractChineseNumber(b);
  return numA - numB;
};

/**
 * 对包含年级字段的数组进行排序
 * @param {Array} arr - 要排序的数组
 * @param {String} gradeField - 年级字段名，默认'grade'
 */
export const sortByGrade = (arr, gradeField = 'grade') => {
  if (!Array.isArray(arr)) return arr;
  
  return [...arr].sort((a, b) => {
    const gradeA = a[gradeField] || '';
    const gradeB = b[gradeField] || '';
    return compareGrade(gradeA, gradeB);
  });
};

/**
 * 对班级名称排序（考虑年级+班级号）
 * 例如：一年级1班、一年级2班、二年级1班
 */
export const sortByClassName = (arr, classField = 'name') => {
  if (!Array.isArray(arr)) return arr;
  
  return [...arr].sort((a, b) => {
    const nameA = a[classField] || '';
    const nameB = b[classField] || '';
    
    // 提取年级
    const gradeA = extractChineseNumber(nameA);
    const gradeB = extractChineseNumber(nameB);
    
    if (gradeA !== gradeB) {
      return gradeA - gradeB;
    }
    
    // 年级相同，比较班级号
    const classNumA = nameA.match(/(\d+)班/);
    const classNumB = nameB.match(/(\d+)班/);
    
    if (classNumA && classNumB) {
      return parseInt(classNumA[1]) - parseInt(classNumB[1]);
    }
    
    // 默认字符串比较
    return nameA.localeCompare(nameB, 'zh-CN');
  });
};

/**
 * 获取排序后的年级选项
 */
export const getSortedGradeOptions = (grades) => {
  if (!Array.isArray(grades)) return [];
  
  return sortByGrade(grades.map(g => 
    typeof g === 'string' ? { grade: g, label: g, value: g } : g
  ), 'grade');
};

/**
 * 汉字数字转阿拉伯数字（完整转换）
 */
export const chineseToNumber = (chinese) => {
  if (!chinese) return 0;
  
  // 直接查表
  if (CHINESE_NUMBER_MAP[chinese]) {
    return CHINESE_NUMBER_MAP[chinese];
  }
  
  // 处理"十X"格式
  if (chinese.startsWith('十')) {
    if (chinese.length === 1) return 10;
    const unit = CHINESE_NUMBER_MAP[chinese[1]];
    return 10 + (unit || 0);
  }
  
  // 处理"X十"或"X十X"格式
  const parts = chinese.split('十');
  if (parts.length === 2) {
    const tens = CHINESE_NUMBER_MAP[parts[0]] || 0;
    const units = CHINESE_NUMBER_MAP[parts[1]] || 0;
    return tens * 10 + units;
  }
  
  return 0;
};

export default {
  extractChineseNumber,
  compareGrade,
  sortByGrade,
  sortByClassName,
  getSortedGradeOptions,
  chineseToNumber
};
