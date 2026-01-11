// 简单的语法检查
const fs = require('fs')

console.log('检查SmartImportExportV2.jsx语法...')

try {
  const filePath = 'frontend/src/components/ImportExport/SmartImportExportV2.jsx'
  const content = fs.readFileSync(filePath, 'utf8')
  
  console.log(`文件大小: ${content.length} 字符`)
  console.log(`文件行数: ${content.split('\n').length} 行`)
  
  // 检查关键语法
  const checks = [
    { name: '导入语句', pattern: /import.*from/, found: false },
    { name: '组件定义', pattern: /const SmartImportExportV2/, found: false },
    { name: '导出语句', pattern: /export default SmartImportExportV2/, found: false },
    { name: 'JSX返回', pattern: /return \(/, found: false },
    { name: '模板字符串', pattern: /`.*\$\{.*\}.*`/, found: false }
  ]
  
  checks.forEach(check => {
    check.found = check.pattern.test(content)
    console.log(`${check.found ? '✅' : '❌'} ${check.name}`)
  })
  
  // 检查可能的语法错误
  const errors = []
  
  // 检查未闭合的字符串
  const lines = content.split('\n')
  lines.forEach((line, index) => {
    if (line.includes('`') && (line.match(/`/g) || []).length % 2 !== 0) {
      errors.push(`第${index + 1}行: 可能有未闭合的模板字符串`)
    }
  })
  
  if (errors.length > 0) {
    console.log('\n发现的问题:')
    errors.forEach(error => console.log(`❌ ${error}`))
  } else {
    console.log('\n✅ 未发现明显的语法错误')
  }
  
} catch (error) {
  console.error('❌ 检查失败:', error.message)
}

console.log('\n检查完成')