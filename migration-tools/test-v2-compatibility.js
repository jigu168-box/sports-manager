#!/usr/bin/env node
/**
 * V2 API兼容性测试工具
 * 自动测试V2 API的各个端点
 */

const axios = require('axios');

class V2CompatibilityTester {
  constructor(baseURL = 'http://localhost:8001/api/v2') {
    this.baseURL = baseURL;
    this.token = null;
    this.results = {
      passed: 0,
      failed: 0,
      tests: []
    };
  }

  // 记录测试结果
  recordTest(name, success, error = null, duration = 0) {
    const result = {
      name,
      success,
      error: error ? error.message : null,
      duration,
      timestamp: new Date().toISOString()
    };
    
    this.results.tests.push(result);
    
    if (success) {
      this.results.passed++;
      console.log(`✅ ${name} (${duration}ms)`);
    } else {
      this.results.failed++;
      console.log(`❌ ${name}: ${error?.message || 'Unknown error'} (${duration}ms)`);
    }
  }

  // 执行API测试
  async testApi(name, apiCall) {
    const startTime = Date.now();
    try {
      await apiCall();
      const duration = Date.now() - startTime;
      this.recordTest(name, true, null, duration);
      return true;
    } catch (error) {
      const duration = Date.now() - startTime;
      this.recordTest(name, false, error, duration);
      return false;
    }
  }

  // 认证测试
  async testAuth() {
    console.log('\n🔐 测试认证功能...');
    
    // 测试登录
    const loginSuccess = await this.testApi('用户登录', async () => {
      const response = await axios.post(`${this.baseURL}/auth/login`, {
        username: 'admin',
        password: 'admin123'
      });
      
      if (!response.data.access_token) {
        throw new Error('登录响应中缺少access_token');
      }
      
      this.token = response.data.access_token;
    });

    if (!loginSuccess) return false;

    // 设置认证头
    const authHeaders = {
      'Authorization': `Bearer ${this.token}`
    };

    // 测试获取当前用户
    await this.testApi('获取当前用户信息', async () => {
      const response = await axios.get(`${this.baseURL}/auth/me`, {
        headers: authHeaders
      });
      
      if (!response.data.username) {
        throw new Error('用户信息响应中缺少username');
      }
    });

    // 测试刷新令牌
    await this.testApi('刷新令牌', async () => {
      const response = await axios.post(`${this.baseURL}/auth/refresh`, {}, {
        headers: authHeaders
      });
      
      if (!response.data.access_token) {
        throw new Error('刷新令牌响应中缺少access_token');
      }
    });

    // 测试登出
    await this.testApi('用户登出', async () => {
      await axios.post(`${this.baseURL}/auth/logout`, {}, {
        headers: authHeaders
      });
    });

    return true;
  }

  // 管理员功能测试
  async testAdmin() {
    console.log('\n👑 测试管理员功能...');
    
    const authHeaders = {
      'Authorization': `Bearer ${this.token}`
    };

    // 测试获取用户列表
    await this.testApi('获取用户列表', async () => {
      const response = await axios.get(`${this.baseURL}/admin/users/`, {
        headers: authHeaders
      });
      
      if (!Array.isArray(response.data.items)) {
        throw new Error('用户列表响应格式错误');
      }
    });

    // 测试系统信息
    await this.testApi('获取系统信息', async () => {
      const response = await axios.get(`${this.baseURL}/admin/system/info`, {
        headers: authHeaders
      });
      
      if (!response.data.app_name) {
        throw new Error('系统信息响应中缺少app_name');
      }
    });

    // 测试系统健康检查
    await this.testApi('系统健康检查', async () => {
      const response = await axios.get(`${this.baseURL}/admin/system/health`, {
        headers: authHeaders
      });
      
      if (response.data.status !== 'healthy') {
        throw new Error(`系统状态异常: ${response.data.status}`);
      }
    });

    // 测试系统统计
    await this.testApi('获取系统统计', async () => {
      const response = await axios.get(`${this.baseURL}/admin/system/statistics`, {
        headers: authHeaders
      });
      
      if (typeof response.data.users?.total !== 'number') {
        throw new Error('系统统计响应格式错误');
      }
    });
  }

  // 学术管理测试
  async testAcademic() {
    console.log('\n🎓 测试学术管理功能...');
    
    const authHeaders = {
      'Authorization': `Bearer ${this.token}`
    };

    // 测试获取学生列表
    await this.testApi('获取学生列表', async () => {
      const response = await axios.get(`${this.baseURL}/academic/students/`, {
        headers: authHeaders
      });
      
      if (!Array.isArray(response.data.items)) {
        throw new Error('学生列表响应格式错误');
      }
    });

    // 测试获取班级列表
    await this.testApi('获取班级列表', async () => {
      const response = await axios.get(`${this.baseURL}/academic/classes/`, {
        headers: authHeaders
      });
      
      if (!Array.isArray(response.data.items)) {
        throw new Error('班级列表响应格式错误');
      }
    });

    // 测试班级编码生成
    await this.testApi('生成班级编码', async () => {
      const response = await axios.get(`${this.baseURL}/academic/classes/codes/generate`, {
        params: {
          grade_code: '21',
          campus_id: 1,
          class_number: 1
        },
        headers: authHeaders
      });
      
      if (!response.data.code) {
        throw new Error('班级编码生成响应中缺少code');
      }
    });

    // 测试班级编码解析
    await this.testApi('解析班级编码', async () => {
      const response = await axios.get(`${this.baseURL}/academic/classes/codes/parse/21011`, {
        headers: authHeaders
      });
      
      if (!response.data.full_name) {
        throw new Error('班级编码解析响应中缺少full_name');
      }
    });
  }

  // 体育管理测试
  async testSports() {
    console.log('\n🏃 测试体育管理功能...');
    
    const authHeaders = {
      'Authorization': `Bearer ${this.token}`
    };

    // 测试获取体测列表
    await this.testApi('获取体测列表', async () => {
      const response = await axios.get(`${this.baseURL}/sports/tests/`, {
        headers: authHeaders
      });
      
      if (typeof response.data.total !== 'number') {
        throw new Error('体测列表响应格式错误');
      }
    });

    // 测试获取体测统计
    await this.testApi('获取体测统计', async () => {
      const response = await axios.get(`${this.baseURL}/sports/tests/statistics/summary`, {
        headers: authHeaders
      });
      
      if (typeof response.data.total_students !== 'number') {
        throw new Error('体测统计响应格式错误');
      }
    });

    // 测试获取国家标准
    await this.testApi('获取国家标准', async () => {
      const response = await axios.get(`${this.baseURL}/sports/tests/standards/national`, {
        params: {
          grade: '7',
          gender: 'male'
        },
        headers: authHeaders
      });
      
      if (!response.data.standards) {
        throw new Error('国家标准响应中缺少standards');
      }
    });
  }

  // 错误处理测试
  async testErrorHandling() {
    console.log('\n⚠️  测试错误处理...');

    // 测试无效端点
    await this.testApi('无效端点处理', async () => {
      try {
        await axios.get(`${this.baseURL}/invalid/endpoint`);
        throw new Error('应该返回404错误');
      } catch (error) {
        if (error.response?.status !== 404) {
          throw new Error(`期望404错误，实际收到${error.response?.status}`);
        }
      }
    });

    // 测试无权限访问
    await this.testApi('无权限访问处理', async () => {
      try {
        await axios.get(`${this.baseURL}/admin/users/`);
        throw new Error('应该返回401或403错误');
      } catch (error) {
        if (![401, 403, 422].includes(error.response?.status)) {
          throw new Error(`期望401/403错误，实际收到${error.response?.status}`);
        }
      }
    });

    // 测试无效参数
    await this.testApi('无效参数处理', async () => {
      try {
        await axios.get(`${this.baseURL}/academic/classes/codes/parse/INVALID`);
        throw new Error('应该返回400错误');
      } catch (error) {
        if (error.response?.status !== 400) {
          throw new Error(`期望400错误，实际收到${error.response?.status}`);
        }
      }
    });
  }

  // 性能测试
  async testPerformance() {
    console.log('\n⚡ 测试性能...');
    
    const authHeaders = {
      'Authorization': `Bearer ${this.token}`
    };

    // 测试并发请求
    await this.testApi('并发请求处理', async () => {
      const promises = Array(5).fill().map(() => 
        axios.get(`${this.baseURL}/academic/students/`, {
          headers: authHeaders
        })
      );
      
      const results = await Promise.all(promises);
      
      if (results.some(r => r.status !== 200)) {
        throw new Error('并发请求中有失败的请求');
      }
    });

    // 测试大数据量请求
    await this.testApi('大数据量请求', async () => {
      const response = await axios.get(`${this.baseURL}/academic/students/`, {
        params: { page_size: 100 },
        headers: authHeaders
      });
      
      if (!Array.isArray(response.data.items)) {
        throw new Error('大数据量请求响应格式错误');
      }
    });
  }

  // 生成测试报告
  generateReport() {
    console.log('\n📊 测试报告');
    console.log('=' * 50);
    console.log(`总测试数: ${this.results.tests.length}`);
    console.log(`通过: ${this.results.passed}`);
    console.log(`失败: ${this.results.failed}`);
    console.log(`成功率: ${((this.results.passed / this.results.tests.length) * 100).toFixed(1)}%`);
    
    if (this.results.failed > 0) {
      console.log('\n❌ 失败的测试:');
      this.results.tests
        .filter(test => !test.success)
        .forEach(test => {
          console.log(`  - ${test.name}: ${test.error}`);
        });
    }

    // 性能统计
    const durations = this.results.tests
      .filter(test => test.success)
      .map(test => test.duration);
    
    if (durations.length > 0) {
      const avgDuration = durations.reduce((a, b) => a + b, 0) / durations.length;
      const maxDuration = Math.max(...durations);
      
      console.log('\n⚡ 性能统计:');
      console.log(`  平均响应时间: ${avgDuration.toFixed(1)}ms`);
      console.log(`  最大响应时间: ${maxDuration}ms`);
    }

    // 保存详细报告
    const report = {
      timestamp: new Date().toISOString(),
      summary: {
        total: this.results.tests.length,
        passed: this.results.passed,
        failed: this.results.failed,
        successRate: (this.results.passed / this.results.tests.length) * 100
      },
      performance: durations.length > 0 ? {
        averageResponseTime: durations.reduce((a, b) => a + b, 0) / durations.length,
        maxResponseTime: Math.max(...durations),
        minResponseTime: Math.min(...durations)
      } : null,
      tests: this.results.tests
    };

    require('fs').writeFileSync('v2-compatibility-report.json', JSON.stringify(report, null, 2));
    console.log('\n📄 详细报告已保存到: v2-compatibility-report.json');
  }

  // 运行完整测试套件
  async runFullTest() {
    console.log('🚀 开始V2 API兼容性测试...');
    console.log(`🔗 测试地址: ${this.baseURL}`);
    
    try {
      // 认证测试（必须先通过）
      const authSuccess = await this.testAuth();
      if (!authSuccess) {
        console.log('\n❌ 认证测试失败，跳过后续测试');
        return;
      }

      // 其他功能测试
      await this.testAdmin();
      await this.testAcademic();
      await this.testSports();
      await this.testErrorHandling();
      await this.testPerformance();

      // 生成报告
      this.generateReport();

      // 总结
      if (this.results.failed === 0) {
        console.log('\n🎉 所有测试通过！V2 API兼容性良好。');
      } else {
        console.log(`\n⚠️  有 ${this.results.failed} 个测试失败，请检查相关功能。`);
      }

    } catch (error) {
      console.error('\n💥 测试过程中发生错误:', error.message);
    }
  }
}

// 命令行工具
if (require.main === module) {
  const baseURL = process.argv[2] || 'http://localhost:8001/api/v2';
  const tester = new V2CompatibilityTester(baseURL);
  tester.runFullTest().catch(console.error);
}

module.exports = V2CompatibilityTester;