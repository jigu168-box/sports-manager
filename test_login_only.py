#!/usr/bin/env python3
"""
测试登录功能
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

def test_login():
    """测试登录"""
    print("🧪 测试登录功能")
    print(f"服务器地址: {BASE_URL}")
    print(f"用户名: {TEST_USERNAME}")
    print(f"密码: {TEST_PASSWORD}")
    print("-" * 50)
    
    login_data = {
        "username": TEST_USERNAME,
        "password": TEST_PASSWORD
    }
    
    try:
        print("📤 发送登录请求...")
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data, timeout=10)
        
        print(f"📥 响应状态码: {response.status_code}")
        print(f"📥 响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 登录成功!")
            print(f"令牌类型: {data.get('token_type')}")
            print(f"过期时间: {data.get('expires_in')}秒")
            print(f"用户信息: {data.get('user_info')}")
            print(f"访问令牌: {data.get('access_token')[:20]}...")
            return data["access_token"]
        else:
            print("❌ 登录失败!")
            print(f"错误内容: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败! 请确认后端服务器正在运行")
        return None
    except requests.exceptions.Timeout:
        print("❌ 请求超时!")
        return None
    except Exception as e:
        print(f"❌ 请求出错: {e}")
        return None

def test_health():
    """测试健康检查"""
    print("\n🏥 测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ 服务器健康检查通过")
            print(f"状态: {data.get('status')}")
            print(f"环境: {data.get('environment')}")
            print(f"版本: {data.get('version')}")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 健康检查出错: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔐 登录功能测试")
    print("=" * 60)
    
    # 先测试健康检查
    test_health()
    
    # 再测试登录
    token = test_login()
    
    print("\n" + "=" * 60)
    if token:
        print("🎉 测试完成 - 登录成功")
    else:
        print("💥 测试失败 - 登录失败")
    print("=" * 60)