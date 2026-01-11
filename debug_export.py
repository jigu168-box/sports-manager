#!/usr/bin/env python3
"""
调试导出功能
"""

import requests
import json

# 配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def main():
    # 1. 登录
    print("🔐 登录...")
    response = requests.post(f"{API_BASE}/auth/login", 
                           json={"username": "admin", "password": "admin123"})
    
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code}")
        return
    
    token = response.json().get('access_token')
    print(f"✅ 登录成功")
    
    # 2. 测试导出
    print("\n📤 测试导出...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/academic/classes/export", 
                              params={"format": "excel"}, 
                              headers=headers)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code != 200:
            print(f"响应内容: {response.text}")
        else:
            print(f"✅ 导出成功，文件大小: {len(response.content)} bytes")
            
    except Exception as e:
        print(f"❌ 导出异常: {e}")

if __name__ == "__main__":
    main()