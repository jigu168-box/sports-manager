#!/usr/bin/env python3
"""
测试V2登录API和前端路由修复
"""

import requests
import json

def test_v2_login():
    """测试V2登录API"""
    print("🔧 测试V2登录API...")
    
    # API端点
    login_url = "http://localhost:8001/api/v2/auth/login"
    
    # 测试数据
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        # 发送登录请求
        print(f"📡 发送登录请求到: {login_url}")
        print(f"📝 登录数据: {login_data}")
        
        response = requests.post(
            login_url,
            json=login_data,  # 使用JSON data
            headers={
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📋 响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 登录成功!")
            print(f"📄 响应数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            # 检查必要字段
            if 'access_token' in result and 'user_info' in result:
                print("✅ 响应包含必要的认证字段")
                return True
            else:
                print("❌ 响应缺少必要的认证字段")
                return False
        else:
            print(f"❌ 登录失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"📄 错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
            except:
                print(f"📄 错误文本: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败: 无法连接到后端服务器")
        print("💡 请确保后端服务器在 http://localhost:8001 运行")
        return False
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return False

def test_v2_current_user(token):
    """测试V2获取当前用户API"""
    print("\n🔧 测试V2获取当前用户API...")
    
    url = "http://localhost:8001/api/v2/auth/current-user"
    
    try:
        response = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=10
        )
        
        print(f"📊 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 获取用户信息成功!")
            print(f"📄 用户信息: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"❌ 获取用户信息失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"📄 错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
            except:
                print(f"📄 错误文本: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始V2 API登录测试")
    print("=" * 50)
    
    # 测试登录
    login_success = test_v2_login()
    
    if login_success:
        print("\n✅ V2登录API测试通过")
        print("\n📋 前端路由修复说明:")
        print("1. ✅ 已修复 ProtectedRoute 组件，现在检查V1和V2认证状态")
        print("2. ✅ 已修复 PublicRoute 组件，现在检查V1和V2认证状态")
        print("3. ✅ V2登录后不会再跳转到V1登录页面")
        print("\n🔧 测试步骤:")
        print("1. 启动前端: npm run dev (在frontend目录)")
        print("2. 访问: http://localhost:5173/login-v2-simple")
        print("3. 使用账号: admin / admin123")
        print("4. 登录成功后应该直接进入系统首页")
    else:
        print("\n❌ V2登录API测试失败")
        print("💡 请检查后端服务器是否正常运行")
    
    print("\n" + "=" * 50)
    print("🏁 测试完成")

if __name__ == "__main__":
    main()