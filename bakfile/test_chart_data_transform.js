/**
 * 测试图表数据转换逻辑
 * 模拟前端组件的数据处理
 */

// 模拟API返回的数据
const apiData = {
  gradeComparison: [
    {"grade": "一年级", "score": 86.3},
    {"grade": "三年级", "score": 86.3},
    {"grade": "二年级", "score": 85.9},
    {"grade": "五年级", "score": 83.8},
    {"grade": "六年级", "score": 90.0},
    {"grade": "四年级", "score": 91.1}
  ],
  genderComparison: [
    {"gender": "male", "score": 85.7},
    {"gender": "female", "score": 89.0}
  ]
}

console.log('=== 测试 GradeTrendChart 数据转换 ===\n')

const gradeData = apiData.gradeComparison

console.log('原始数据:', gradeData)
console.log('数据类型:', typeof gradeData)
console.log('是否为数组:', Array.isArray(gradeData))
console.log('数据长度:', gradeData.length)

// 模拟组件的数据转换逻辑
const gradeChartData = gradeData
  .filter(item => item && (item.grade || item.score !== undefined))
  .map(item => ({
    grade: String(item.grade || '未知'),
    score: typeof item.score === 'number' && !isNaN(item.score) ? item.score : 0
  }))

console.log('\n转换后的数据:', gradeChartData)
console.log('转换后长度:', gradeChartData.length)

if (gradeChartData.length > 0) {
  console.log('\n✓ GradeTrendChart 数据转换成功')
  gradeChartData.forEach((item, i) => {
    console.log(`  [${i}] grade: "${item.grade}" (${typeof item.grade}), score: ${item.score} (${typeof item.score})`)
  })
} else {
  console.log('\n✗ GradeTrendChart 数据转换失败 - 结果为空')
}

console.log('\n=== 测试 GenderComparisonChart 数据转换 ===\n')

const genderData = apiData.genderComparison

console.log('原始数据:', genderData)
console.log('数据类型:', typeof genderData)
console.log('是否为数组:', Array.isArray(genderData))
console.log('数据长度:', genderData.length)

// 模拟组件的数据转换逻辑
const genderChartData = genderData
  .filter(item => item && (item.gender || item.score !== undefined))
  .map(item => ({
    gender: item.gender === 'male' ? '男生' : item.gender === 'female' ? '女生' : String(item.gender || '未知'),
    score: typeof item.score === 'number' && !isNaN(item.score) ? item.score : 0,
    type: '平均分'
  }))

console.log('\n转换后的数据:', genderChartData)
console.log('转换后长度:', genderChartData.length)

if (genderChartData.length > 0) {
  console.log('\n✓ GenderComparisonChart 数据转换成功')
  genderChartData.forEach((item, i) => {
    console.log(`  [${i}] gender: "${item.gender}" (${typeof item.gender}), score: ${item.score} (${typeof item.score})`)
  })
} else {
  console.log('\n✗ GenderComparisonChart 数据转换失败 - 结果为空')
}
