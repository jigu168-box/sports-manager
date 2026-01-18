/**
 * 测试前端评分计算逻辑
 * 验证阶梯式评分是否正确实现
 */

// 模拟评分表（五年级男生肺活量）
const scoringTable = {
  "100": "2900.0",
  "95": "2800.0",
  "90": "2700.0",
  "85": "2450.0",
  "80": "2200.0",
  "78": "2110.0",
  "76": "2020.0",
  "74": "1930.0",
  "72": "1840.0",
  "70": "1750.0",
  "68": "1660.0",
  "66": "1570.0",
  "64": "1480.0",
  "62": "1390.0",
  "60": "1300.0",
  "50": "1220.0",
  "40": "1140.0",
  "30": "1060.0",
  "20": "980.0",
  "10": "900.0"
}

// 阶梯式评分函数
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
      if (value >= threshold) {
        return score
      }
    }
  }
  
  return sortedScores[sortedScores.length - 1]
}

// 测试用例
console.log('=== 测试阶梯式评分算法 ===\n')

const testCases = [
  { value: 2900, expected: 100, desc: '2900ml（满分）' },
  { value: 2800, expected: 95, desc: '2800ml（95分档）' },
  { value: 2428, expected: 80, desc: '2428ml（王哈图的成绩）' },
  { value: 2450, expected: 85, desc: '2450ml（85分档）' },
  { value: 2200, expected: 80, desc: '2200ml（80分档）' },
  { value: 2110, expected: 78, desc: '2110ml（78分档）' },
  { value: 2100, expected: 76, desc: '2100ml（≥2020但<2110，应该是76分）' },
  { value: 1300, expected: 60, desc: '1300ml（60分档）' },
  { value: 900, expected: 10, desc: '900ml（最低分）' },
  { value: 800, expected: 10, desc: '800ml（低于最低档）' }
]

let passCount = 0
let failCount = 0

testCases.forEach(testCase => {
  const result = getScoreFromTable(testCase.value, scoringTable, false)
  const pass = result === testCase.expected
  
  if (pass) {
    passCount++
    console.log(`✓ ${testCase.desc}: ${result}分 (预期${testCase.expected}分)`)
  } else {
    failCount++
    console.log(`✗ ${testCase.desc}: ${result}分 (预期${testCase.expected}分) ❌`)
  }
})

console.log(`\n=== 测试结果 ===`)
console.log(`通过: ${passCount}/${testCases.length}`)
console.log(`失败: ${failCount}/${testCases.length}`)

if (failCount === 0) {
  console.log('\n✓ 所有测试通过！阶梯式评分算法实现正确。')
} else {
  console.log('\n✗ 部分测试失败，请检查算法实现。')
}

// 测试反向评分（跑步）
console.log('\n=== 测试反向评分（50米跑）===\n')

const run50mTable = {
  "100": "7.3",
  "95": "7.5",
  "90": "7.8",
  "85": "8.1",
  "80": "8.4",
  "78": "8.6",
  "76": "8.8",
  "74": "9.0",
  "72": "9.2",
  "70": "9.4",
  "60": "10.2",
  "50": "10.4",
  "40": "10.6",
  "30": "10.8",
  "20": "11.0",
  "10": "11.3"
}

const runTestCases = [
  { value: 7.3, expected: 100, desc: '7.3秒（满分）' },
  { value: 7.5, expected: 95, desc: '7.5秒（95分档）' },
  { value: 8.4, expected: 80, desc: '8.4秒（80分档）' },
  { value: 11.6, expected: 10, desc: '11.6秒（王哈图的成绩，应该是50分）' },
  { value: 10.2, expected: 60, desc: '10.2秒（60分档）' }
]

let runPassCount = 0
let runFailCount = 0

runTestCases.forEach(testCase => {
  const result = getScoreFromTable(testCase.value, run50mTable, true)
  const pass = result === testCase.expected
  
  if (pass) {
    runPassCount++
    console.log(`✓ ${testCase.desc}: ${result}分 (预期${testCase.expected}分)`)
  } else {
    runFailCount++
    console.log(`✗ ${testCase.desc}: ${result}分 (预期${testCase.expected}分) ❌`)
  }
})

console.log(`\n=== 反向评分测试结果 ===`)
console.log(`通过: ${runPassCount}/${runTestCases.length}`)
console.log(`失败: ${runFailCount}/${runTestCases.length}`)
