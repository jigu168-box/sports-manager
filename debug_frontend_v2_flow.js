// 前端V2登录流程调试脚本
// 在浏览器控制台中运行此脚本

console.log('🔧 开始V2登录流程调试...');

// 1. 检查Redux store状态
function checkReduxState() {
    console.log('\n1️⃣ 检查Redux状态:');
    
    // 尝试获取Redux store
    const store = window.__REDUX_STORE__ || 
                  (window.__REDUX_DEVTOOLS_EXTENSION__ && window.__REDUX_DEVTOOLS_EXTENSION__.getState()) ||
                  null;
    
    if (store) {
        console.log('✅ Redux store可用');
        console.log('📊 完整状态:', store);
        
        if (store.auth) {
            console.log('📊 V1认证状态:', store.auth);
        } else {
            console.log('❌ V1认证状态不存在');
        }
        
        if (store.authV2) {
            console.log('📊 V2认证状态:', store.authV2);
        } else {
            console.log('❌ V2认证状态不存在');
        }
    } else {
        console.log('❌ 无法访问Redux store');
        console.log('💡 请确保Redux DevTools已安装并启用');
    }
}

// 2. 检查本地存储
function checkLocalStorage() {
    console.log('\n2️⃣ 检查本地存储:');
    
    try {
        const token = localStorage.getItem('access_token');
        const userInfo = localStorage.getItem('user_info');
        const persistRoot = localStorage.getItem('persist:root');
        
        console.log('🔑 Token:', token ? `存在 (${token.substring(0, 30)}...)` : '不存在');
        console.log('👤 用户信息:', userInfo ? '存在' : '不存在');
        console.log('💾 Redux持久化:', persistRoot ? '存在' : '不存在');
        
        if (userInfo) {
            try {
                const user = JSON.parse(userInfo);
                console.log('👤 用户详情:', user);
            } catch (e) {
                console.log('❌ 用户信息解析失败:', e.message);
            }
        }
        
        if (persistRoot) {
            try {
                const persist = JSON.parse(persistRoot);
                console.log('💾 持久化状态:', persist);
            } catch (e) {
                console.log('❌ 持久化状态解析失败:', e.message);
            }
        }
    } catch (error) {
        console.log('❌ 检查本地存储失败:', error.message);
    }
}

// 3. 模拟V2登录
async function simulateV2Login() {
    console.log('\n3️⃣ 模拟V2登录:');
    
    try {
        const response = await fetch('http://localhost:8001/api/v2/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                username: 'admin',
                password: 'admin123'
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('✅ V2登录成功:', data);
            
            // 存储到localStorage
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('user_info', JSON.stringify(data.user_info));
            
            console.log('💾 已存储到localStorage');
            return data;
        } else {
            const errorData = await response.json();
            console.log('❌ V2登录失败:', response.status, errorData);
            return null;
        }
    } catch (error) {
        console.log('❌ V2登录请求失败:', error.message);
        return null;
    }
}

// 4. 检查路由保护逻辑
function checkRouteProtection() {
    console.log('\n4️⃣ 检查路由保护逻辑:');
    
    try {
        const token = localStorage.getItem('access_token');
        const userInfo = localStorage.getItem('user_info');
        
        // 模拟当前的认证状态
        const authV1 = {
            isAuthenticated: false,
            token: null,
            loading: false
        };
        
        const authV2 = {
            isAuthenticated: !!token,
            token: token,
            loading: false
        };
        
        console.log('📊 模拟V1状态:', authV1);
        console.log('📊 模拟V2状态:', authV2);
        
        // 路由保护逻辑
        const loading = authV1?.loading || authV2?.loading;
        const isV1Authenticated = authV1?.isAuthenticated && authV1?.token;
        const isV2Authenticated = authV2?.isAuthenticated && authV2?.token;
        
        console.log('🔄 Loading状态:', loading);
        console.log('🔐 V1认证状态:', isV1Authenticated);
        console.log('🔐 V2认证状态:', isV2Authenticated);
        
        if (loading) {
            console.log('➡️ 路由结果: 显示加载状态');
        } else if (!isV1Authenticated && !isV2Authenticated) {
            console.log('➡️ 路由结果: 重定向到 /login');
            console.log('❌ 这就是问题所在！V2已登录但仍重定向到登录页');
        } else {
            console.log('➡️ 路由结果: 允许访问受保护页面');
            console.log('✅ 路由保护正常工作');
        }
        
        return {
            loading,
            isV1Authenticated,
            isV2Authenticated,
            shouldRedirectToLogin: !isV1Authenticated && !isV2Authenticated
        };
    } catch (error) {
        console.log('❌ 检查路由保护失败:', error.message);
        return null;
    }
}

// 5. 检查React组件状态
function checkReactState() {
    console.log('\n5️⃣ 检查React组件状态:');
    
    // 尝试获取React DevTools
    if (window.__REACT_DEVTOOLS_GLOBAL_HOOK__) {
        console.log('✅ React DevTools可用');
        console.log('💡 请在React DevTools中检查App组件的state和props');
    } else {
        console.log('❌ React DevTools不可用');
        console.log('💡 请安装React DevTools扩展');
    }
    
    // 检查当前URL
    console.log('🌐 当前URL:', window.location.href);
    console.log('📍 当前路径:', window.location.pathname);
}

// 6. 完整的调试流程
async function fullDebug() {
    console.log('🚀 开始完整调试流程...');
    console.log('=' * 50);
    
    checkReduxState();
    checkLocalStorage();
    
    const loginResult = await simulateV2Login();
    if (loginResult) {
        console.log('\n🔄 登录后重新检查状态...');
        checkLocalStorage();
        const routeResult = checkRouteProtection();
        
        if (routeResult && routeResult.shouldRedirectToLogin) {
            console.log('\n❌ 发现问题: V2登录成功但仍会重定向到登录页');
            console.log('💡 可能的原因:');
            console.log('   1. Redux状态未正确更新');
            console.log('   2. 组件未正确读取authV2状态');
            console.log('   3. 路由保护逻辑有问题');
        } else {
            console.log('\n✅ 路由保护逻辑正常');
        }
    }
    
    checkReactState();
    
    console.log('\n🏁 调试完成');
    console.log('💡 请检查上述输出，找出问题所在');
}

// 导出函数供手动调用
window.debugV2 = {
    checkReduxState,
    checkLocalStorage,
    simulateV2Login,
    checkRouteProtection,
    checkReactState,
    fullDebug
};

console.log('✅ 调试脚本已加载');
console.log('💡 使用方法:');
console.log('   - debugV2.fullDebug() - 运行完整调试');
console.log('   - debugV2.checkReduxState() - 检查Redux状态');
console.log('   - debugV2.simulateV2Login() - 模拟V2登录');
console.log('   - debugV2.checkRouteProtection() - 检查路由保护');

// 自动运行完整调试
fullDebug();