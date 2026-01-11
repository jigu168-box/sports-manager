#!/usr/bin/env python3
"""
简单API测试
"""

import requests
import json

def test_simple_api():
    """简单API测试"""
    print("=== 简单API测试 ===")
    
    try:
        # 1. 测试健康检查
        health_url = "http://localhost:8001/health"
        response = requests.get(health_url, timeout=5)
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            print(f"响应: {response.json()}")
        
        # 2. 测试登录 - 尝试不同的密码
        login_url = "http://localhost:8001/api/v1/auth/login"
        
        # 尝试常见的管理员密码
        passwords = ["admin123", "123456", "admin", "password"]
        
        for password in passwords:
            login_data = {
                "username": "admin_user",
                "password": password
            }
            
            response = requests.post(login_url, json=login_data, timeout=5)
            print(f"尝试密码 '{password}': {response.status_code}")
            
            if response.status_code == 200:
                token = response.json().get("access_token")
                print(f"✅ 登录成功，密码: {password}")
                
                # 测试学生API
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                students_url = "http://localhost:8001/api/v1/students/"
                response = requests.get(students_url, headers=headers, timeout=10)
                print(f"学生API: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ 学生API成功: {result.get('total', 0)} 个学生")
                else:
                    print(f"❌ 学生API失败: {response.text}")
                
                return
            else:
                print(f"  响应: {response.text}")
        
        print("❌ 所有密码都失败了")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

if __name__ == "__main__":
    test_simple_api()