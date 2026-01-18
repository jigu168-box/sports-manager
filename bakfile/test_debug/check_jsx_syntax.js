#!/usr/bin/env node
/**
 * 检查JSX文件语法
 */

const fs = require('fs');
const path = require('path');

function checkJSXSyntax(filePath) {
    console.log(`=== 检查 ${filePath} 语法 ===`);
    
    try {
        // 读取文件内容
        const content = fs.readFileSync(filePath, 'utf8');
        
        // 基本语法检查
        const issues = [];
        
        // 检查Python风格注释
        const pythonComments = content.match(/^\s*#/gm);
        if (pythonComments) {
            issues.push(`发现Python风格注释: ${pythonComments.length} 处`);
        }
        
        // 检查未闭合的括号
        const openBraces = (content.match(/\{/g) || []).length;
        const closeBraces = (content.match(/\}/g) || []).length;
        if (openBraces !== closeBraces) {
            issues.push(`大括号不匹配: 开 ${openBraces}, 闭 ${closeBraces}`);
        }
        
        const openParens = (content.match(/\(/g) || []).length;
        const closeParens = (content.match(/\)/g) || []).length;
        if (openParens !== closeParens) {
            issues.push(`圆括号不匹配: 开 ${openParens}, 闭 ${closeParens}`);
        }
        
        const openBrackets = (content.match(/\[/g) || []).length;
        const closeBrackets = (content.match(/\]/g) || []).length;
        if (openBrackets !== closeBrackets) {
            issues.push(`方括号不匹配: 开 ${openBrackets}, 闭 ${closeBrackets}`);
        }
        
        // 检查常见的语法错误
        const semicolonErrors = content.match(/;\s*}/g);
        if (semicolonErrors) {
            issues.push(`可能的多余分号: ${semicolonErrors.length} 处`);
        }
        
        if (issues.length === 0) {
            console.log('✓ 语法检查通过');
            return true;
        } else {
            console.log('✗ 发现语法问题:');
            issues.forEach(issue => console.log(`  - ${issue}`));
            return false;
        }
        
    } catch (error) {
        console.log(`✗ 检查失败: ${error.message}`);
        return false;
    }
}

// 检查ClassesV2.jsx文件
const filePath = 'sports-web/src/pages/ClassesV2.jsx';
const isValid = checkJSXSyntax(filePath);

if (isValid) {
    console.log('\n🎉 文件语法正确！');
} else {
    console.log('\n❌ 文件存在语法问题，请修复后再试。');
}