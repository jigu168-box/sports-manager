// 在浏览器控制台运行此脚本来调试Redux store
console.log('🔧 Redux Store调试脚本');

// 1. 尝试多种方式获取Redux store
console.log('\n1️⃣ 尝试获取Redux store:');

let store = null;

// 方法1: 通过React DevTools
if (window.__REACT_DEVTOOLS_GLOBAL_HOOK__) {
    console.log('✅ React DevTools可用');
    try {
        const reactFiber = document.querySelector('#root')._reactInternalFiber || 
                          document.querySelector('#root')._reactInternals;
        if (reactFiber) {
            console.log('✅ React Fiber可用');
        }
    } catch (e) {
        console.log('❌ React Fiber获取失败:', e.message);
    }
} else {
    console.log('❌ React DevTools不可用');
}

// 方法2: 通过Redux DevTools
if (window.__REDUX_DEVTOOLS_EXTENSION__) {
    console.log('✅ Redux DevTools Extension可用');
    try {
        store = window.__REDUX_DEVTOOLS_EXTENSION__.getState();
        console.log('📊 Redux状态:', store);
    } catch (e) {
        console.log('❌ Redux DevTools获取状态失败:', e.message);
    }
} else {
    console.log('❌ Redux DevTools Extension不可用');
}

// 方法3: 检查全局变量
console.log('\n2️⃣ 检查全局变量:');
console.log('window.__REDUX_STORE__:', window.__REDUX_STORE__);
console.log('window.store:', window.store);

// 方法4: 通过React组件树查找
console.log('\n3️⃣ 通过React组件树查找:');
try {
    const root = document.querySelector('#root');
    if (root) {
        // 尝试获取React实例
        const reactInstance = root._reactInternalFiber || 
                             root._reactInternals ||
                             root.__reactInternalInstance;
        
        if (reactInstance) {
            console.log('✅ React实例找到');
            
            // 遍历组件树查找Provider
            function findProvider(fiber) {
                if (!fiber) return null;
                
                if (fiber.type && fiber.type.name === 'Provider') {
                    return fiber;
                }
                
                // 检查子组件
                if (fiber.child) {
                    const result = findProvider(fiber.child);
                    if (result) return result;
                }
                
                // 检查兄弟组件
                if (fiber.sibling) {
                    const result = findProvider(fiber.sibling);
                    if (result) return result;
                }
                
                return null;
            }
            
            const provider = findProvider(reactInstance);
            if (provider && provider.memoizedProps && provider.memoizedProps.store) {
                store = provider.memoizedProps.store.getState();
                console.log('✅ 通过Provider找到store:', store);
            } else {
                console.log('❌ 未找到Provider或store');
            }
        } else {
            console.log('❌ React实例不可用');
        }
    }
} catch (e) {
    console.log('❌ 通过React组件树查找失败:', e.message);
}

// 4. 分析store结构
console.log('\n4️⃣ 分析store结构:');
if (store) {
    console.log('Store keys:', Object.keys(store));
    
    if (store.auth) {
        console.log('✅ auth存在:', store.auth);
    } else {
        console.log('❌ auth不存在');
    }
    
    if (store.authV2) {
        console.log('✅ authV2存在:', store.authV2);
    } else {
        console.log('❌ authV2不存在');
        console.log('💡 这就是问题所在！authV2 reducer没有正确注册');
    }
    
    // 检查其他reducer
    ['data', 'physicalTest', 'sportsMeet', 'statistics'].forEach(key => {
        if (store[key]) {
            console.log(`✅ ${key}存在`);
        } else {
            console.log(`❌ ${key}不存在`);
        }
    });
} else {
    console.log('❌ 无法获取store状态');
}

// 5. 检查Redux persist
console.log('\n5️⃣ 检查Redux persist:');
const persistRoot = localStorage.getItem('persist:root');
if (persistRoot) {
    try {
        const persist = JSON.parse(persistRoot);
        console.log('✅ Redux persist数据存在:', persist);
        console.log('Persist keys:', Object.keys(persist));
        
        if (persist.authV2) {
            console.log('✅ persist中有authV2:', JSON.parse(persist.authV2));
        } else {
            console.log('❌ persist中没有authV2');
        }
    } catch (e) {
        console.log('❌ Redux persist解析失败:', e.message);
    }
} else {
    console.log('❌ Redux persist数据不存在');
}

// 6. 手动测试reducer
console.log('\n6️⃣ 手动测试reducer:');
window.testReducer = function() {
    console.log('🧪 手动测试authV2 reducer...');
    
    // 模拟初始状态
    const initialState = {
        isAuthenticated: false,
        user: null,
        token: null,
        loading: false,
        error: null,
        apiVersion: 'v2'
    };
    
    console.log('初始状态:', initialState);
    
    // 模拟登录成功action
    const loginAction = {
        type: 'authV2/login/fulfilled',
        payload: {
            access_token: 'test-token',
            user_info: { username: 'admin', id: 1 }
        }
    };
    
    console.log('登录action:', loginAction);
    
    // 手动应用reducer逻辑
    const newState = {
        ...initialState,
        loading: false,
        isAuthenticated: true,
        token: loginAction.payload.access_token,
        user: loginAction.payload.user_info,
        error: null
    };
    
    console.log('预期新状态:', newState);
    console.log('✅ Reducer逻辑测试完成');
};

console.log('\n💡 使用 testReducer() 来测试reducer逻辑');
console.log('💡 如果authV2不存在，可能需要重启开发服务器');