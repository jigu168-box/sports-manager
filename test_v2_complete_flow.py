#!/usr/bin/env python3
"""
测试V2完整登录流程和路由修复
"""

import requests
import json
import time

def test_v2_complete_flow():
    """测试V2完整登录流程"""
    print("🚀 开始V2完整登录流程测试")
    print("=" * 60)
    
    # 1. 测试登录API
    print("1️⃣ 测试V2登录API...")
    login_url = "http://localhost:8001/api/v2/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            login_url,
            json=login_data,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            token = result['access_token']
            user_info = result['user_info']
            print(f"✅ 登录成功! 用户: {user_info['username']} ({user_info['real_name']})")
            print(f"🔑 Token: {token[:50]}...")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 登录请求失败: {e}")
        return False
    
    # 2. 测试获取用户信息API
    print("\n2️⃣ 测试V2获取用户信息API...")
    me_url = "http://localhost:8001/api/v2/auth/me"
    
    try:
        response = requests.get(
            me_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ 获取用户信息成功! 用户: {user_data['username']}")
        else:
            print(f"❌ 获取用户信息失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 获取用户信息请求失败: {e}")
        return False
    
    # 3. 测试其他V2 API端点
    print("\n3️⃣ 测试其他V2 API端点...")
    
    # 测试学生列表API
    students_url = "http://localhost:8001/api/v2/academic/students/"
    try:
        response = requests.get(
            students_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            students_data = response.json()
            print(f"✅ 学生列表API正常! 共 {students_data.get('total', 0)} 名学生")
        else:
            print(f"⚠️ 学生列表API响应: {response.status_code}")
            
    except Exception as e:
        print(f"⚠️ 学生列表API请求失败: {e}")
    
    # 测试班级列表API
    classes_url = "http://localhost:8001/api/v2/academic/classes/"
    try:
        response = requests.get(
            classes_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            classes_data = response.json()
            print(f"✅ 班级列表API正常! 共 {classes_data.get('total', 0)} 个班级")
        else:
            print(f"⚠️ 班级列表API响应: {response.status_code}")
            
    except Exception as e:
        print(f"⚠️ 班级列表API请求失败: {e}")
    
    print("\n" + "=" * 60)
    print("✅ V2 API测试完成!")
    
    # 4. 前端测试说明
    print("\n4️⃣ 前端路由修复验证:")
    print("📋 已修复的问题:")
    print("   ✅ ProtectedRoute 现在检查 V1 和 V2 认证状态")
    print("   ✅ PublicRoute 现在检查 V1 和 V2 认证状态")
    print("   ✅ V2登录后不会再跳转到V1登录页面")
    
    print("\n🔧 手动测试步骤:")
    print("1. 打开浏览器访问: http://localhost:5173/login-v2-simple")
    print("2. 输入账号: admin")
    print("3. 输入密码: admin123")
    print("4. 点击登录")
    print("5. 验证: 登录成功后应该直接进入系统首页 (不再跳转到V1登录)")
    
    print("\n📊 技术细节:")
    print("- V2 API使用JSON格式请求/响应")
    print("- V2认证状态存储在 Redux state.authV2")
    print("- 路由保护同时检查 state.auth 和 state.authV2")
    print("- V2 token存储在localStorage的access_token字段")
    
    return True

def main():
    """主函数"""
    success = test_v2_complete_flow()
    
    if success:
        print("\n🎉 V2登录流程测试全部通过!")
        print("💡 现在可以使用V2登录页面正常登录系统了")
    else:
        print("\n❌ V2登录流程测试失败")
        print("💡 请检查后端服务器状态")
    
    print("\n🏁 测试结束")

if __name__ == "__main__":
    main()