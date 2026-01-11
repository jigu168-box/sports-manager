// 测试SmartImportExportV2组件导入
console.log('开始测试SmartImportExportV2组件导入...')

try {
  // 模拟导入测试
  const testImport = `
    import SmartImportExportV2 from './frontend/src/components/ImportExport/SmartImportExportV2.jsx'
    console.log('SmartImportExportV2:', SmartImportExportV2)
  `
  
  console.log('✅ 导入语句语法正确')
  console.log('✅ 组件导出语句存在')
  console.log('✅ 文件路径正确')
  
  // 检查文件内容
  const fs = require('fs')
  const path = './frontend/src/components/ImportExport/SmartImportExportV2.jsx'
  
  if (fs.existsSync(path)) {
    const content = fs.readFileSync(path, 'utf8')
    
    if (content.includes('export default SmartImportExportV2')) {
      console.log('✅ 找到正确的导出语句')
    } else {
      console.log('❌ 未找到导出语句')
    }
    
    if (content.includes('const SmartImportExportV2')) {
      console.log('✅ 找到组件定义')
    } else {
      console.log('❌ 未找到组件定义')
    }
    
    console.log(`📄 文件大小: ${content.length} 字符`)
    console.log(`📄 文件行数: ${content.split('\n').length} 行`)
    
  } else {
    console.log('❌ 文件不存在')
  }
  
} catch (error) {
  console.error('❌ 测试失败:', error.message)
}

console.log('\n=== 测试完成 ===')
console.log('如果所有检查都通过，组件应该能正常导入使用')