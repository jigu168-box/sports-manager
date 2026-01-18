// 测试解析逻辑

const criteria = {
  excellent: {
    value: "139.0"
  }
}

const excellentValue = parseFloat(
  criteria.excellent?.min_count || 
  criteria.excellent?.value || 
  criteria.excellent
)

console.log('criteria:', criteria)
console.log('excellentValue:', excellentValue)
console.log('类型:', typeof excellentValue)

// 测试加分计算
const actualValue = 193
const extraValue = actualValue - excellentValue

console.log('\n加分计算:')
console.log('实际成绩:', actualValue)
console.log('满分标准:', excellentValue)
console.log('额外次数:', extraValue)

// 加分表
const BONUS_TABLE = {
  20: 40, 19: 38, 18: 36, 17: 34, 16: 32, 15: 30, 14: 28, 13: 26, 12: 24, 11: 22,
  10: 20, 9: 18, 8: 16, 7: 14, 6: 12, 5: 10, 4: 8, 3: 6, 2: 4, 1: 2
}

// 查表
const sortedKeys = Object.keys(BONUS_TABLE).map(Number).sort((a, b) => b - a)
let bonusScore = 0

for (const bonusPoint of sortedKeys) {
  const threshold = BONUS_TABLE[bonusPoint]
  if (extraValue >= threshold) {
    bonusScore = bonusPoint
    console.log(`找到匹配: 额外${extraValue}次 >= ${threshold}次 → 加${bonusPoint}分`)
    break
  }
}

console.log('\n最终加分:', bonusScore)
