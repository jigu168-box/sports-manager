#!/usr/bin/env python3
"""
测试V2登录时序问题
"""

import requests
import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def test_v2_login_timing():
    """测试V2登录的时序问题"""
    print("🔧 测试V2登录时序问题...")
    
    # 配置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    # chrome_options.add_argument('--headless')  # 注释掉以便观察
    
    try:
        # 启动浏览器
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        
        print("🌐 打开V2登录页面...")
        driver.get("http://localhost:5173/login-v2-simple")
        
        # 等待页面加载
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        
        print("📝 填写登录信息...")
        username_input = driver.find_element(By.NAME, "username")
        password_input = driver.find_element(By.NAME, "password")
        
        username_input.send_keys("admin")
        password_input.send_keys("admin123")
        
        # 在登录前检查Redux状态
        print("🔍 登录前检查Redux状态...")
        redux_state_before = driver.execute_script("""
            return {
                localStorage: {
                    token: localStorage.getItem('access_token'),
                    userInfo: localStorage.getItem('user_info'),
                    persist: localStorage.getItem('persist:root')
                },
                url: window.location.href,
                pathname: window.location.pathname
            };
        """)
        
        print(f"📊 登录前状态: {json.dumps(redux_state_before, indent=2)}")
        
        # 点击登录按钮
        print("🔐 点击登录按钮...")
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()
        
        # 等待登录处理
        time.sleep(2)
        
        # 检查登录后的状态
        print("🔍 登录后检查状态...")
        redux_state_after = driver.execute_script("""
            return {
                localStorage: {
                    token: localStorage.getItem('access_token'),
                    userInfo: localStorage.getItem('user_info'),
                    persist: localStorage.getItem('persist:root')
                },
                url: window.location.href,
                pathname: window.location.pathname,
                reduxState: window.__REDUX_DEVTOOLS_EXTENSION__ ? 
                    window.__REDUX_DEVTOOLS_EXTENSION__.getState() : null
            };
        """)
        
        print(f"📊 登录后状态: {json.dumps(redux_state_after, indent=2, default=str)}")
        
        # 检查是否跳转到了正确的页面
        current_url = driver.current_url
        print(f"🌐 当前URL: {current_url}")
        
        if "/login" in current_url:
            print("❌ 问题确认: 登录后跳转回了登录页面")
            
            # 等待更长时间看是否会自动跳转
            print("⏳ 等待5秒看是否会自动跳转...")
            time.sleep(5)
            
            final_url = driver.current_url
            print(f"🌐 5秒后URL: {final_url}")
            
            if "/login" in final_url:
                print("❌ 确认问题: 5秒后仍在登录页面")
                
                # 手动检查Redux状态
                final_state = driver.execute_script("""
                    // 尝试多种方式获取Redux状态
                    const methods = [];
                    
                    // 方法1: Redux DevTools
                    if (window.__REDUX_DEVTOOLS_EXTENSION__) {
                        try {
                            methods.push({
                                method: 'DevTools',
                                state: window.__REDUX_DEVTOOLS_EXTENSION__.getState()
                            });
                        } catch (e) {
                            methods.push({
                                method: 'DevTools',
                                error: e.message
                            });
                        }
                    }
                    
                    // 方法2: 检查React组件
                    const reactRoot = document.querySelector('#root');
                    if (reactRoot && reactRoot._reactInternalFiber) {
                        methods.push({
                            method: 'React Fiber',
                            available: true
                        });
                    }
                    
                    // 方法3: 检查localStorage
                    methods.push({
                        method: 'localStorage',
                        token: localStorage.getItem('access_token'),
                        userInfo: localStorage.getItem('user_info')
                    });
                    
                    return methods;
                """)
                
                print(f"🔍 详细状态检查: {json.dumps(final_state, indent=2, default=str)}")
                
            else:
                print("✅ 延迟跳转成功")
        else:
            print("✅ 登录后正确跳转到首页")
        
        # 保持浏览器打开一段时间以便观察
        print("⏳ 保持浏览器打开10秒以便观察...")
        time.sleep(10)
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass

def main():
    """主函数"""
    print("🚀 开始V2登录时序问题测试")
    print("=" * 50)
    
    # 首先确保后端API正常
    print("1️⃣ 检查后端API...")
    try:
        response = requests.get("http://localhost:8001/api/v2/", timeout=5)
        if response.status_code == 200:
            print("✅ 后端API正常")
        else:
            print(f"⚠️ 后端API响应异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 后端API不可用: {e}")
        return
    
    # 检查前端是否运行
    print("2️⃣ 检查前端...")
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        if response.status_code == 200:
            print("✅ 前端正常")
        else:
            print(f"⚠️ 前端响应异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 前端不可用: {e}")
        return
    
    # 运行浏览器测试
    print("3️⃣ 运行浏览器测试...")
    test_v2_login_timing()
    
    print("\n🏁 测试完成")

if __name__ == "__main__":
    main()