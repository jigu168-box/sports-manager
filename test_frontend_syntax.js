// 简单的语法检查测试
// 检查Classes.jsx是否有语法错误

const fs = require('fs');
const path = require('path');

function checkSyntax() {
  try {
    const filePath = path.join(__dirname, 'frontend/src/pages/Classes.jsx');
    const content = fs.readFileSync(filePath, 'utf8');
    
    // 检查是否有未配对的async/await
    const awaitMatches = content.match(/await\s+/g) || [];
    const asyncMatches = content.match(/async\s+/g) || [];
    
    console.log('=== 语法检查结果 ===');
    console.log(`找到 ${awaitMatches.length} 个 await 关键字`);
    console.log(`找到 ${asyncMatches.length} 个 async 关键字`);
    
    // 检查是否有在非async函数中使用await的情况
    const lines = content.split('\n');
    let inAsyncFunction = false;
    let braceCount = 0;
    let asyncFunctionStart = -1;
    
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      const lineNum = i + 1;
      
      // 检查async函数开始
      if (line.includes('async') && (line.includes('=>') || line.includes('function'))) {
        inAsyncFunction = true;
        asyncFunctionStart = lineNum;
        braceCount = 0;
      }
      
      // 计算大括号
      const openBraces = (line.match(/{/g) || []).length;
      const closeBraces = (line.match(/}/g) || []).length;
      braceCount += openBraces - closeBraces;
      
      // 检查async函数结束
      if (inAsyncFunction && braceCount < 0) {
        inAsyncFunction = false;
        asyncFunctionStart = -1;
      }
      
      // 检查await使用
      if (line.includes('await') && !inAsyncFunction) {
        console.log(`❌ 第${lineNum}行: 在非async函数中使用await`);
        console.log(`   ${line.trim()}`);
        return false;
      }
    }
    
    console.log('✅ 语法检查通过，没有发现async/await语法错误');
    return true;
    
  } catch (error) {
    console.error('❌ 检查过程中发生错误:', error.message);
    return false;
  }
}

if (require.main === module) {
  const result = checkSyntax();
  process.exit(result ? 0 : 1);
}

module.exports = { checkSyntax };