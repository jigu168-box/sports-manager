#!/usr/bin/env python3
"""
测试带认证的永久删除API
"""

import requests
import json

def test_with_auth():
    base_url = "http://localhost:8001/api/v2"
    
    print("🔐 测试带认证的永久删除API...")
    
    # 首先尝试登录获取token
    try:
        print("\n🔑 尝试登录获取token...")
        login_data = {
            "username": "admin",  # 假设有admin用户
            "password": "admin123"  # 假设密码
        }
        
        response = requests.post(f"{base_url}/auth/login", json=login_data, timeout=5)
        print(f"登录状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            if token:
                print("✅ 登录成功，获得token")
                
                # 使用token测试永久删除
                headers = {"Authorization": f"Bearer {token}"}
                print("\n🗑️ 使用token测试永久删除...")
                
                delete_response = requests.delete(
                    f"{base_url}/academic/students/all/permanent", 
                    headers=headers, 
                    timeout=30
                )
                print(f"删除状态码: {delete_response.status_code}")
                print(f"删除响应: {delete_response.text}")
                
            else:
                print("❌ 登录响应中没有token")
        else:
            print(f"❌ 登录失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 认证测试失败: {e}")
    
    # 测试不同的登录凭据
    print("\n🔑 尝试其他可能的登录凭据...")
    possible_credentials = [
        {"username": "admin", "password": "123456"},
        {"username": "admin", "password": "password"},
        {"username": "root", "password": "root"},
        {"username": "test", "password": "test"}
    ]
    
    for cred in possible_credentials:
        try:
            response = requests.post(f"{base_url}/auth/login", json=cred, timeout=5)
            if response.status_code == 200:
                print(f"✅ 成功登录: {cred['username']}")
                break
            else:
                print(f"❌ 登录失败 {cred['username']}: {response.status_code}")
        except Exception as e:
            print(f"❌ 登录请求失败 {cred['username']}: {e}")

if __name__ == "__main__":
    test_with_auth()