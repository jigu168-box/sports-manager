// 前端状态调试和修复脚本
// 在浏览器控制台中运行此脚本来诊断问题

console.log('🔍 开始前端状态诊断...');

// 1. 检查Redux状态
function checkReduxState() {
    console.log('\n📊 检查Redux状态:');
    
    try {
        // 获取store (假设store在window上或通过React DevTools)
        const state = window.__REDUX_DEVTOOLS_EXTENSION__ ? 
            window.__REDUX_DEVTOOLS_EXTENSION__.getState() : 
            null;
            
        if (!state) {
            console.log('❌ 无法获取Redux状态，请确保Redux DevTools已安装');
            return;
        }
        
        // 检查dataV2状态
        const dataV2 = state.dataV2;
        if (dataV2) {
            console.log('✅ dataV2状态存在');
            console.log('📊 学生数据:', {
                total: dataV2.students?.total,
                items: dataV2.students?.items?.length,
                loading: dataV2.students?.loading,
                error: dataV2.students?.error
            });
            
            console.log('📊 统计数据:', dataV2.statistics);
        } else {
            console.log('❌ dataV2状态不存在');
        }
        
        // 检查authV2状态
        const authV2 = state.authV2;
        if (authV2) {
            console.log('✅ authV2状态存在');
            console.log('👤 用户信息:', {
                isAuthenticated: authV2.isAuthenticated,
                user: authV2.user,
                role: authV2.user?.role
            });
        } else {
            console.log('❌ authV2状态不存在');
        }
        
    } catch (error) {
        console.log('❌ 检查Redux状态失败:', error);
    }
}

// 2. 检查API连接
async function checkAPIConnection() {
    console.log('\n🌐 检查API连接:');
    
    const baseURL = 'http://localhost:8001';
    
    // 检查统计API
    try {
        const statsResponse = await fetch(`${baseURL}/v2/academic/students/statistics`);
        if (statsResponse.ok) {
            const stats = await statsResponse.json();
            console.log('✅ 统计API正常:', stats);
        } else {
            console.log('❌ 统计API错误:', statsResponse.status, statsResponse.statusText);
        }
    } catch (error) {
        console.log('❌ 统计API连接失败:', error.message);
    }
    
    // 检查学生列表API
    try {
        const studentsResponse = await fetch(`${baseURL}/v2/academic/students/`);
        if (studentsResponse.ok) {
            const students = await studentsResponse.json();
            console.log('✅ 学生列表API正常:', {
                total: students.total,
                items: students.items?.length
            });
        } else {
            console.log('❌ 学生列表API错误:', studentsResponse.status, studentsResponse.statusText);
        }
    } catch (error) {
        console.log('❌ 学生列表API连接失败:', error.message);
    }
    
    // 检查离校学生API
    try {
        const inactiveResponse = await fetch(`${baseURL}/v2/academic/students/?status=inactive`);
        if (inactiveResponse.ok) {
            const inactive = await inactiveResponse.json();
            console.log('✅ 离校学生API正常:', {
                total: inactive.total,
                items: inactive.items?.length
            });
        } else {
            console.log('❌ 离校学生API错误:', inactiveResponse.status, inactiveResponse.statusText);
        }
    } catch (error) {
        console.log('❌ 离校学生API连接失败:', error.message);
    }
}

// 3. 检查DOM元素状态
function checkDOMElements() {
    console.log('\n🎯 检查DOM元素状态:');
    
    // 检查永久删除按钮
    const deleteButton = document.querySelector('button[danger="true"]');
    if (deleteButton) {
        const isDisabled = deleteButton.disabled || deleteButton.hasAttribute('disabled');
        console.log('🔘 永久删除按钮:', {
            exists: true,
            disabled: isDisabled,
            text: deleteButton.textContent,
            className: deleteButton.className
        });
    } else {
        console.log('❌ 找不到永久删除按钮');
    }
    
    // 检查导入按钮
    const importButton = document.querySelector('button[title*="导入"], button:contains("导入")');
    if (importButton) {
        console.log('📥 导入按钮:', {
            exists: true,
            disabled: importButton.disabled,
            text: importButton.textContent
        });
    } else {
        console.log('❌ 找不到导入按钮');
    }
    
    // 检查表格数据
    const tableRows = document.querySelectorAll('.ant-table-tbody tr');
    console.log('📋 表格行数:', tableRows.length);
    
    // 检查统计显示
    const statusStats = document.querySelector('[title*="离校"]');
    if (statusStats) {
        console.log('📊 状态统计显示:', statusStats.textContent);
    }
}

// 4. 模拟修复操作
function simulateFixActions() {
    console.log('\n🔧 模拟修复操作:');
    
    // 模拟刷新数据
    console.log('🔄 尝试刷新数据...');
    
    // 检查是否有刷新按钮
    const refreshButton = document.querySelector('button[title*="刷新"], .anticon-reload');
    if (refreshButton) {
        console.log('✅ 找到刷新按钮，可以点击刷新');
        // refreshButton.click(); // 取消注释以实际点击
    } else {
        console.log('❌ 找不到刷新按钮');
    }
    
    // 检查过滤器状态
    const filters = document.querySelectorAll('.ant-table-filter-trigger');
    console.log('🔍 过滤器数量:', filters.length);
}

// 5. 生成修复建议
function generateFixSuggestions() {
    console.log('\n💡 修复建议:');
    
    console.log('1. 数据不一致问题:');
    console.log('   - 运行后端修复脚本: python fix_student_data_logic.py');
    console.log('   - 检查数据库中的实际数据');
    
    console.log('2. 永久删除按钮灰色:');
    console.log('   - 检查Redux中students.total的值');
    console.log('   - 确保fetchStudentsV2被正确调用');
    console.log('   - 验证用户权限');
    
    console.log('3. 无法导入:');
    console.log('   - 检查用户是否为管理员');
    console.log('   - 验证API连接');
    console.log('   - 检查文件格式和字段映射');
    
    console.log('4. 立即尝试的操作:');
    console.log('   - 刷新页面: location.reload()');
    console.log('   - 清除localStorage: localStorage.clear()');
    console.log('   - 重新登录');
}

// 6. 主诊断函数
async function diagnoseStudentSystem() {
    console.log('🏥 学生管理系统诊断工具');
    console.log('=' * 50);
    
    // 执行所有检查
    checkReduxState();
    await checkAPIConnection();
    checkDOMElements();
    simulateFixActions();
    generateFixSuggestions();
    
    console.log('\n✅ 诊断完成！');
    console.log('请根据上述信息进行相应的修复操作。');
}

// 7. 快速修复函数
function quickFix() {
    console.log('⚡ 执行快速修复...');
    
    // 清除可能的缓存问题
    if (typeof localStorage !== 'undefined') {
        const keysToRemove = [];
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (key && (key.includes('student') || key.includes('redux'))) {
                keysToRemove.push(key);
            }
        }
        keysToRemove.forEach(key => localStorage.removeItem(key));
        console.log('🧹 清除了相关localStorage数据');
    }
    
    // 尝试刷新数据
    if (window.location.pathname.includes('students')) {
        console.log('🔄 建议刷新页面以重新加载数据');
        const shouldRefresh = confirm('是否要刷新页面来重新加载数据？');
        if (shouldRefresh) {
            window.location.reload();
        }
    }
}

// 导出函数到全局作用域
window.diagnoseStudentSystem = diagnoseStudentSystem;
window.quickFix = quickFix;
window.checkReduxState = checkReduxState;
window.checkAPIConnection = checkAPIConnection;

// 自动运行诊断
console.log('🚀 自动运行诊断...');
console.log('💡 可用命令:');
console.log('  - diagnoseStudentSystem() : 完整诊断');
console.log('  - quickFix() : 快速修复');
console.log('  - checkReduxState() : 检查Redux状态');
console.log('  - checkAPIConnection() : 检查API连接');

// 延迟执行以确保页面加载完成
setTimeout(() => {
    diagnoseStudentSystem();
}, 1000);