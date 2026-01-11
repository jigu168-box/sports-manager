#!/usr/bin/env python3
"""
测试前端修复是否生效
"""

import requests
import json

BASE_URL = "http://localhost:8003"

def test_login_and_get_token():
    """测试登录并获取令牌"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"username": "admin_user", "password": "admin123"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print("✅ 登录成功，获取到令牌")
            print(f"   令牌前缀: {token[:20]}...")
            return token
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ 登录异常: {str(e)}")
        return None

def test_user_reset_password(token):
    """测试用户重置密码API"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # 先创建一个测试用户
        user_data = {
            "username": f"test_reset_user",
            "password": "TestPass123!",
            "real_name": "重置密码测试用户",
            "email": "reset@example.com",
            "role": "teacher"
        }
        
        create_response = requests.post(
            f"{BASE_URL}/api/v1/users/",
            json=user_data,
            headers=headers,
            timeout=10
        )
        
        if create_response.status_code == 200:
            user_id = create_response.json().get("user", {}).get("id")
            print(f"✅ 创建测试用户成功，ID: {user_id}")
            
            # 测试重置密码
            reset_response = requests.post(
                f"{BASE_URL}/api/v1/users/{user_id}/reset-password",
                headers=headers,
                timeout=10
            )
            
            if reset_response.status_code == 200:
                data = reset_response.json()
                print("✅ 重置密码API正常")
                print(f"   消息: {data.get('message')}")
                if data.get('temporary_password'):
                    print(f"   临时密码: {data.get('temporary_password')}")
                
                # 清理测试用户
                requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
                return True
            else:
                print(f"❌ 重置密码失败: {reset_response.status_code}")
                print(f"   响应: {reset_response.text}")
                return False
        else:
            print(f"❌ 创建测试用户失败: {create_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 重置密码测试异常: {str(e)}")
        return False

def test_class_apis(token):
    """测试班级管理API"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # 测试刷新学生人数
        refresh_response = requests.post(
            f"{BASE_URL}/api/v1/classes/refresh-student-count",
            headers=headers,
            timeout=10
        )
        
        if refresh_response.status_code == 200:
            print("✅ 刷新学生人数API正常")
            print(f"   消息: {refresh_response.json().get('message')}")
        else:
            print(f"❌ 刷新学生人数失败: {refresh_response.status_code}")
            print(f"   响应: {refresh_response.text}")
            return False
        
        # 测试获取班级列表（不测试清除全部班级，太危险）
        classes_response = requests.get(
            f"{BASE_URL}/api/v1/classes/?page=1&page_size=5",
            headers=headers,
            timeout=10
        )
        
        if classes_response.status_code == 200:
            data = classes_response.json()
            print("✅ 获取班级列表API正常")
            print(f"   总班级数: {data.get('total')}")
            return True
        else:
            print(f"❌ 获取班级列表失败: {classes_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 班级管理API测试异常: {str(e)}")
        return False

def main():
    print("🚀 前端修复验证测试")
    
    # 测试登录
    token = test_login_and_get_token()
    if not token:
        return False
    
    # 测试用户重置密码
    if not test_user_reset_password(token):
        return False
    
    # 测试班级管理API
    if not test_class_apis(token):
        return False
    
    print("\n🎉 所有前端修复验证通过！")
    print("✅ 令牌问题已修复")
    print("✅ 用户管理功能正常")
    print("✅ 班级管理功能正常")
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)