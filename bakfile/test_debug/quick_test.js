// 快速系统测试
const http = require('http');

function testEndpoint(path, expectedStatus = 200) {
    return new Promise((resolve) => {
        const options = {
            hostname: 'localhost',
            port: 5173,
            path: path,
            method: 'GET',
            timeout: 3000
        };

        const req = http.request(options, (res) => {
            resolve({ 
                path,
                success: res.statusCode === expectedStatus,
                status: res.statusCode
            });
        });

        req.on('error', (err) => {
            resolve({ 
                path,
                success: false,
                error: err.message
            });
        });

        req.on('timeout', () => {
            resolve({ 
                path,
                success: false,
                error: 'Timeout'
            });
        });

        req.end();
    });
}

async function runQuickTest() {
    console.log('🚀 快速系统测试...\n');

    // 测试前端主页
    const frontendTest = await testEndpoint('/');
    console.log(`前端主页: ${frontendTest.success ? '✅' : '❌'} (${frontendTest.status || frontendTest.error})`);

    // 测试后端健康检查
    const backendOptions = {
        hostname: 'localhost',
        port: 8000,
        path: '/health',
        method: 'GET',
        timeout: 3000
    };

    const backendTest = await new Promise((resolve) => {
        const req = http.request(backendOptions, (res) => {
            resolve({ success: res.statusCode === 200, status: res.statusCode });
        });
        req.on('error', (err) => resolve({ success: false, error: err.message }));
        req.on('timeout', () => resolve({ success: false, error: 'Timeout' }));
        req.end();
    });

    console.log(`后端API: ${backendTest.success ? '✅' : '❌'} (${backendTest.status || backendTest.error})`);

    const allGood = frontendTest.success && backendTest.success;
    console.log(`\n总体状态: ${allGood ? '✅ 系统正常' : '❌ 发现问题'}`);
    
    if (allGood) {
        console.log('\n🎉 系统运行正常！可以访问 http://localhost:5173');
    }
}

runQuickTest();