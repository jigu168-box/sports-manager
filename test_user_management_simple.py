#!/usr/bin/env python3
"""
用户管理功能简单测试
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8003"

def test_login():
    """测试登录"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"username": "admin_user", "password": "admin123"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 登录成功")
            return data.get("access_token")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 登录异常: {str(e)}")
        return None

def test_create_user(token):
    """测试创建用户"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        user_data = {
            "username": f"test_user_{int(datetime.now().timestamp())}",
            "password": "TestPass123!",
            "real_name": "测试用户",
            "email": "test@example.com",
            "phone": "13800138000",
            "role": "teacher"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/users/",
            json=user_data,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 用户创建成功")
            return data.get("user", {}).get("id")
        else:
            print(f"❌ 创建用户失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 创建用户异常: {str(e)}")
        return None

def test_get_users(token):
    """测试获取用户列表"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(
            f"{BASE_URL}/api/v1/auth/users?page=1&page_size=10",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 获取用户列表成功")
            print(f"   总用户数: {data.get('total')}")
            return True
        else:
            print(f"❌ 获取用户列表失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 获取用户列表异常: {str(e)}")
        return False

def main():
    print("🚀 用户管理功能简单测试")
    
    # 测试登录
    token = test_login()
    if not token:
        return False
    
    # 测试获取用户列表
    if not test_get_users(token):
        return False
    
    # 测试创建用户
    user_id = test_create_user(token)
    if not user_id:
        return False
    
    print("🎉 所有测试通过！")
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)