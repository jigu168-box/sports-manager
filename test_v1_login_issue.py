#!/usr/bin/env python3
"""
测试V1登录问题
"""

import requests
import json

# 测试配置
V1_BASE_URL = "http://localhost:8001/api/v1"
V2_BASE_URL = "http://localhost:8001/api/v2"
TEST_USER = {"username": "admin", "password": "admin123"}

def test_v1_login():
    """测试V1登录"""
    print("=== 测试V1登录 ===")
    
    # 尝试V1登录 - 正确的端点路径
    response = requests.post(f"{V1_BASE_URL}/auth/login", json=TEST_USER)
    print(f"V1登录响应状态: {response.status_code}")
    print(f"V1登录响应内容: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ V1登录成功")
        return data.get('access_token')
    else:
        print("❌ V1登录失败")
        return None

def test_v2_login():
    """测试V2登录"""
    print("\n=== 测试V2登录 ===")
    
    # 尝试V2登录
    response = requests.post(f"{V2_BASE_URL}/auth/login", json=TEST_USER)
    print(f"V2登录响应状态: {response.status_code}")
    print(f"V2登录响应内容: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ V2登录成功")
        return data.get('access_token')
    else:
        print("❌ V2登录失败")
        return None

def check_user_exists():
    """检查用户是否存在"""
    print("\n=== 检查用户数据库状态 ===")
    
    # 先通过V2登录获取token
    v2_token = test_v2_login()
    if not v2_token:
        print("无法获取V2 token，跳过用户检查")
        return
    
    # 使用V2 API检查用户列表
    headers = {"Authorization": f"Bearer {v2_token}"}
    response = requests.get(f"{V2_BASE_URL}/admin/users/", headers=headers)
    
    if response.status_code == 200:
        users = response.json().get('items', [])
        print(f"数据库中的用户数量: {len(users)}")
        
        admin_users = [u for u in users if u.get('username') == 'admin']
        if admin_users:
            admin_user = admin_users[0]
            print(f"找到admin用户:")
            print(f"  用户名: {admin_user.get('username')}")
            print(f"  角色: {admin_user.get('role')}")
            print(f"  状态: {admin_user.get('status')}")
            print(f"  ID: {admin_user.get('id')}")
        else:
            print("❌ 未找到admin用户")
    else:
        print(f"获取用户列表失败: {response.status_code}")

def test_v1_endpoints():
    """测试V1端点是否可用"""
    print("\n=== 测试V1端点可用性 ===")
    
    # 测试V1认证端点
    try:
        response = requests.post(f"{V1_BASE_URL}/auth/login", json={})
        print(f"V1登录端点状态: {response.status_code}")
    except Exception as e:
        print(f"V1登录端点连接失败: {e}")
    
    # 测试V1学生端点
    try:
        response = requests.get(f"{V1_BASE_URL}/students/")
        print(f"V1学生端点状态: {response.status_code}")
    except Exception as e:
        print(f"V1学生端点连接失败: {e}")

def create_admin_user_if_missing():
    """如果admin用户不存在，创建一个"""
    print("\n=== 尝试创建admin用户 ===")
    
    # 先通过V2登录检查
    v2_token = requests.post(f"{V2_BASE_URL}/auth/login", json=TEST_USER)
    
    if v2_token.status_code != 200:
        print("V2登录也失败，可能需要创建admin用户")
        
        # 尝试直接创建admin用户（如果有创建用户的端点）
        create_user_data = {
            "username": "admin",
            "password": "admin123",
            "role": "admin",
            "status": "active"
        }
        
        # 尝试通过V2创建用户
        response = requests.post(f"{V2_BASE_URL}/admin/users/", json=create_user_data)
        print(f"创建用户响应: {response.status_code}")
        print(f"创建用户内容: {response.text}")

def main():
    """主测试函数"""
    print("开始诊断V1登录问题...")
    
    # 测试V1端点可用性
    test_v1_endpoints()
    
    # 测试V1登录
    v1_token = test_v1_login()
    
    # 测试V2登录对比
    v2_token = test_v2_login()
    
    # 检查用户数据库状态
    if v2_token:
        check_user_exists()
    
    # 如果都失败，尝试创建用户
    if not v1_token and not v2_token:
        create_admin_user_if_missing()
    
    print("\n=== 诊断结果 ===")
    if v1_token and v2_token:
        print("✅ V1和V2登录都正常")
    elif v2_token and not v1_token:
        print("⚠️ V2登录正常，V1登录失败")
        print("建议：使用V2登录页面 http://localhost:3000/login-v2-simple")
    elif v1_token and not v2_token:
        print("⚠️ V1登录正常，V2登录失败")
        print("建议：使用V1登录页面 http://localhost:3000/login")
    else:
        print("❌ V1和V2登录都失败")
        print("建议：检查后端服务和数据库状态")

if __name__ == "__main__":
    main()