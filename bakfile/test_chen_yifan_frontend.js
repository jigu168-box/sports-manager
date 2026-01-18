/**
 * 测试陈一凡的前端评分计算
 */

// 模拟一年级男生肺活量评分表
const vitalCapacityScoringTable = {
  "100": "1700.0",
  "95": "1600.0",
  "90": "1500.0",
  "85": "1400.0",
  "80": "1300.0",
  "78": "1240.0",
  "76": "1180.0",
  "74": "1120.0",
  "72": "1060.0",
  "70": "1000.0",
  "68": "940.0",
  "66": "880.0",
  "64": "820.0",
  "62": "760.0",
  "60": "700.0",
  "50": "660.0",
  "40": "620.0",
  "30": "580.0",
  "20": "540.0",
  "10": "500.0"
}

// 阶梯式评分函数（从前端代码复制）
function getScoreFromTable(value, scoringTable, isReverse = false) {
  if (!scoringTable || typeof scoringTable !== 'object') {
    console.warn('评分表格式错误:', scoringTable)
    return 70
  }
  
  const sortedScores = Object.keys(scoringTable)
    .map(Number)
    .sort((a, b) => b - a)
  
  if (sortedScores.length === 0) {
    console.warn('评分表为空')
    return 70
  }
  
  if (isReverse) {
    for (const score of sortedScores) {
      const threshold = parseFloat(scoringTable[score])
      if (value <= threshold) {
        return score
      }
    }
  } else {
    for (const score of sortedScores) {
      const threshold = parseFloat(scoringTable[score])
      console.log(`检查: ${value} >= ${threshold} (${score}分)?`, value >= threshold)
      if (value >= threshold) {
        return score
      }
    }
  }
  
  return sortedScores[sortedScores.length - 1]
}

console.log('=== 测试陈一凡肺活量评分 ===\n')
console.log('学生: 陈一凡')
console.log('年级: 一年级')
console.log('性别: 男')
console.log('肺活量: 1712ml')
console.log('\n评分表:')
Object.keys(vitalCapacityScoringTable)
  .map(Number)
  .sort((a, b) => b - a)
  .slice(0, 5)
  .forEach(score => {
    console.log(`  ${score}分: ${vitalCapacityScoringTable[score]}`)
  })

console.log('\n计算过程:')
const score = getScoreFromTable(1712, vitalCapacityScoringTable, false)

console.log(`\n最终得分: ${score}分`)
console.log(`预期得分: 100分`)
console.log(`结果: ${score === 100 ? '✓ 正确' : '✗ 错误'}`)
