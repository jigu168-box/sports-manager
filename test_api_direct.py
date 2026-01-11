#!/usr/bin/env python3
"""
直接测试API端点
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_health():
    """测试健康检查"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"健康检查失败: {e}")
        return False

def test_school_info():
    """测试学校信息API"""
    try:
        # 先登录获取token
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        
        if response.status_code != 200:
            print(f"登录失败: {response.status_code}")
            return False
            
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 测试获取学校信息
        response = requests.get(f"{BASE_URL}/api/v1/school/info", headers=headers)
        print(f"获取学校信息: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"学校信息: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误响应: {response.text}")
            
        return response.status_code == 200
        
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🧪 直接API测试")
    print("=" * 30)
    
    if test_health():
        print("✅ 后端服务正常")
        test_school_info()
    else:
        print("❌ 后端服务异常")