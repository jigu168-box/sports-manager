#!/usr/bin/env node
/**
 * 迁移检查工具
 * 检查V1到V2迁移的完成度和潜在问题
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

class MigrationChecker {
  constructor() {
    this.results = {
      v1ApiCalls: [],
      v2ApiCalls: [],
      missingV2Services: [],
      potentialIssues: [],
      migrationProgress: 0
    };
  }

  // 扫描文件中的API调用
  scanApiCalls(filePath, content) {
    const v1Patterns = [
      /\/api\/v1\//g,
      /api\.post\(['"]\/api\/v1/g,
      /api\.get\(['"]\/api\/v1/g,
      /api\.put\(['"]\/api\/v1/g,
      /api\.delete\(['"]\/api\/v1/g
    ];

    const v2Patterns = [
      /\/api\/v2\//g,
      /apiV2\./g,
      /authV2Service/g,
      /adminV2Service/g,
      /academicV2Service/g,
      /sportsV2Service/g
    ];

    // 检查V1 API调用
    v1Patterns.forEach(pattern => {
      const matches = content.match(pattern);
      if (matches) {
        this.results.v1ApiCalls.push({
          file: filePath,
          count: matches.length,
          pattern: pattern.toString()
        });
      }
    });

    // 检查V2 API调用
    v2Patterns.forEach(pattern => {
      const matches = content.match(pattern);
      if (matches) {
        this.results.v2ApiCalls.push({
          file: filePath,
          count: matches.length,
          pattern: pattern.toString()
        });
      }
    });
  }

  // 递归扫描目录
  scanDirectory(dirPath, extensions = ['.js', '.jsx', '.ts', '.tsx']) {
    if (!fs.existsSync(dirPath)) {
      console.warn(`⚠️  目录不存在: ${dirPath}`);
      return;
    }

    const items = fs.readdirSync(dirPath);
    
    items.forEach(item => {
      const itemPath = path.join(dirPath, item);
      const stat = fs.statSync(itemPath);
      
      if (stat.isDirectory() && !item.startsWith('.') && item !== 'node_modules') {
        this.scanDirectory(itemPath, extensions);
      } else if (stat.isFile() && extensions.some(ext => item.endsWith(ext))) {
        try {
          const content = fs.readFileSync(itemPath, 'utf8');
          this.scanApiCalls(itemPath, content);
        } catch (error) {
          console.warn(`⚠️  无法读取文件: ${itemPath}`);
        }
      }
    });
  }

  // 检查V2服务文件是否存在
  checkV2Services() {
    const requiredServices = [
      'frontend/src/services/apiV2.js',
      'frontend/src/services/apiV2Config.js',
      'frontend/src/services/authV2.js'
    ];

    const optionalServices = [
      'frontend/src/services/adminV2.js',
      'frontend/src/services/academicV2.js',
      'frontend/src/services/sportsV2.js'
    ];

    [...requiredServices, ...optionalServices].forEach(servicePath => {
      if (!fs.existsSync(servicePath)) {
        this.results.missingV2Services.push({
          path: servicePath,
          required: requiredServices.includes(servicePath)
        });
      }
    });
  }

  // 检查潜在问题
  checkPotentialIssues() {
    // 检查是否有混合使用V1和V2的文件
    const v1Files = new Set(this.results.v1ApiCalls.map(call => call.file));
    const v2Files = new Set(this.results.v2ApiCalls.map(call => call.file));
    
    const mixedFiles = [...v1Files].filter(file => v2Files.has(file));
    
    mixedFiles.forEach(file => {
      this.results.potentialIssues.push({
        type: 'mixed_api_versions',
        file,
        message: '文件中同时使用了V1和V2 API'
      });
    });

    // 检查是否有硬编码的API URL
    // 这里可以添加更多检查逻辑
  }

  // 计算迁移进度
  calculateProgress() {
    const totalV1Calls = this.results.v1ApiCalls.reduce((sum, call) => sum + call.count, 0);
    const totalV2Calls = this.results.v2ApiCalls.reduce((sum, call) => sum + call.count, 0);
    const totalCalls = totalV1Calls + totalV2Calls;
    
    if (totalCalls === 0) {
      this.results.migrationProgress = 0;
    } else {
      this.results.migrationProgress = Math.round((totalV2Calls / totalCalls) * 100);
    }
  }

  // 生成报告
  generateReport() {
    console.log('\n📊 API V2 迁移检查报告');
    console.log('=' * 50);
    
    console.log(`\n🎯 迁移进度: ${this.results.migrationProgress}%`);
    
    console.log(`\n📈 API调用统计:`);
    console.log(`  V1 API调用: ${this.results.v1ApiCalls.reduce((sum, call) => sum + call.count, 0)} 次`);
    console.log(`  V2 API调用: ${this.results.v2ApiCalls.reduce((sum, call) => sum + call.count, 0)} 次`);
    
    if (this.results.v1ApiCalls.length > 0) {
      console.log(`\n🔍 仍在使用V1 API的文件:`);
      this.results.v1ApiCalls.forEach(call => {
        console.log(`  - ${call.file} (${call.count} 次调用)`);
      });
    }
    
    if (this.results.missingV2Services.length > 0) {
      console.log(`\n❌ 缺失的V2服务文件:`);
      this.results.missingV2Services.forEach(service => {
        const status = service.required ? '[必需]' : '[可选]';
        console.log(`  - ${service.path} ${status}`);
      });
    }
    
    if (this.results.potentialIssues.length > 0) {
      console.log(`\n⚠️  潜在问题:`);
      this.results.potentialIssues.forEach(issue => {
        console.log(`  - ${issue.file}: ${issue.message}`);
      });
    }
    
    console.log(`\n📝 建议:`);
    if (this.results.migrationProgress < 100) {
      console.log(`  1. 继续迁移剩余的 ${this.results.v1ApiCalls.length} 个文件`);
    }
    if (this.results.missingV2Services.some(s => s.required)) {
      console.log(`  2. 创建缺失的必需服务文件`);
    }
    if (this.results.potentialIssues.length > 0) {
      console.log(`  3. 解决 ${this.results.potentialIssues.length} 个潜在问题`);
    }
    if (this.results.migrationProgress === 100) {
      console.log(`  🎉 迁移已完成！可以考虑移除V1 API支持`);
    }
  }

  // 生成JSON报告
  generateJsonReport(outputPath = 'migration-report.json') {
    const report = {
      timestamp: new Date().toISOString(),
      progress: this.results.migrationProgress,
      summary: {
        v1ApiCalls: this.results.v1ApiCalls.reduce((sum, call) => sum + call.count, 0),
        v2ApiCalls: this.results.v2ApiCalls.reduce((sum, call) => sum + call.count, 0),
        missingServices: this.results.missingV2Services.length,
        potentialIssues: this.results.potentialIssues.length
      },
      details: this.results
    };
    
    fs.writeFileSync(outputPath, JSON.stringify(report, null, 2));
    console.log(`\n📄 详细报告已保存到: ${outputPath}`);
  }

  // 执行完整检查
  async runFullCheck() {
    console.log('🔍 开始检查API V2迁移状态...\n');
    
    // 扫描前端代码
    console.log('📂 扫描前端代码...');
    this.scanDirectory('frontend/src');
    
    // 检查V2服务文件
    console.log('🔧 检查V2服务文件...');
    this.checkV2Services();
    
    // 检查潜在问题
    console.log('⚠️  检查潜在问题...');
    this.checkPotentialIssues();
    
    // 计算进度
    this.calculateProgress();
    
    // 生成报告
    this.generateReport();
    this.generateJsonReport();
  }
}

// 命令行工具
if (require.main === module) {
  const checker = new MigrationChecker();
  checker.runFullCheck().catch(console.error);
}

module.exports = MigrationChecker;