// 在浏览器控制台运行此脚本来检查V2状态
console.log('🔧 V2状态检查脚本');

// 1. 检查localStorage
console.log('\n1️⃣ localStorage状态:');
console.log('Token:', localStorage.getItem('access_token'));
console.log('User Info:', localStorage.getItem('user_info'));
console.log('Persist Root:', localStorage.getItem('persist:root'));

// 2. 检查Redux状态 (如果可用)
console.log('\n2️⃣ Redux状态:');
if (window.__REDUX_DEVTOOLS_EXTENSION__) {
    try {
        const state = window.__REDUX_DEVTOOLS_EXTENSION__.getState();
        console.log('完整Redux状态:', state);
        console.log('V1认证:', state?.auth);
        console.log('V2认证:', state?.authV2);
    } catch (e) {
        console.log('Redux DevTools错误:', e.message);
    }
} else {
    console.log('Redux DevTools不可用');
}

// 3. 检查当前URL
console.log('\n3️⃣ 当前状态:');
console.log('URL:', window.location.href);
console.log('路径:', window.location.pathname);

// 4. 模拟路由保护逻辑
console.log('\n4️⃣ 路由保护逻辑模拟:');
const token = localStorage.getItem('access_token');
const userInfo = localStorage.getItem('user_info');

const mockAuthV1 = { isAuthenticated: false, token: null, loading: false };
const mockAuthV2 = { 
    isAuthenticated: !!(token && userInfo), 
    token: token, 
    loading: false 
};

console.log('模拟V1状态:', mockAuthV1);
console.log('模拟V2状态:', mockAuthV2);

const isV1Auth = mockAuthV1.isAuthenticated && mockAuthV1.token;
const isV2Auth = mockAuthV2.isAuthenticated && mockAuthV2.token;

console.log('V1认证结果:', isV1Auth);
console.log('V2认证结果:', isV2Auth);
console.log('应该允许访问:', isV1Auth || isV2Auth);

if (!isV1Auth && !isV2Auth) {
    console.log('❌ 问题: 应该重定向到登录页');
} else {
    console.log('✅ 正常: 应该允许访问');
}

// 5. 手动触发V2登录测试
window.testV2Login = async function() {
    console.log('\n🔧 手动V2登录测试:');
    
    try {
        const response = await fetch('http://localhost:8001/api/v2/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: 'admin', password: 'admin123' })
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('✅ 登录成功:', data);
            
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('user_info', JSON.stringify(data.user_info));
            
            console.log('💾 已存储到localStorage');
            console.log('🔄 请刷新页面或重新检查状态');
        } else {
            console.log('❌ 登录失败:', response.status);
        }
    } catch (error) {
        console.log('❌ 请求失败:', error.message);
    }
};

console.log('\n💡 使用 testV2Login() 来手动测试登录');