// 测试认证导入
console.log('测试认证模块导入...')

try {
  // 尝试导入认证函数
  import('./store/authSlice.js').then(authModule => {
    console.log('authSlice模块导入成功')
    console.log('可用的导出:', Object.keys(authModule))
    
    if (authModule.loginUser) {
      console.log('✅ loginUser函数可用')
      console.log('loginUser类型:', typeof authModule.loginUser)
    } else {
      console.log('❌ loginUser函数不可用')
    }
    
    if (authModule.clearError) {
      console.log('✅ clearError函数可用')
    } else {
      console.log('❌ clearError函数不可用')
    }
    
  }).catch(error => {
    console.error('导入失败:', error)
  })
  
} catch (error) {
  console.error('测试失败:', error)
}