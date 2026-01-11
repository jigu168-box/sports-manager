#!/usr/bin/env python3
"""
调试JWT令牌问题
"""

import sys
from pathlib import Path
import requests
import json

# 添加项目根目录到Python路径
project_root = Path(__file__).parent / "backend"
sys.path.insert(0, str(project_root))

from auth import AuthService
from jose import jwt, JWTError

# 测试配置
BASE_URL = "http://localhost:8001"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

def test_token_flow():
    """测试完整的令牌流程"""
    print("🔐 调试JWT令牌问题")
    print("=" * 60)
    
    # 1. 登录获取令牌
    print("1. 登录获取令牌...")
    login_data = {
        "username": TEST_USERNAME,
        "password": TEST_PASSWORD
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
            return
        
        data = response.json()
        token = data["access_token"]
        user_info = data["user_info"]
        
        print(f"✅ 登录成功")
        print(f"用户ID: {user_info['id']}")
        print(f"用户名: {user_info['username']}")
        print(f"令牌: {token[:50]}...")
        
    except Exception as e:
        print(f"❌ 登录请求失败: {e}")
        return
    
    # 2. 解析令牌
    print(f"\n2. 解析令牌...")
    try:
        # 使用AuthService验证令牌
        payload = AuthService.verify_token(token)
        if payload:
            print(f"✅ 令牌验证成功")
            print(f"载荷: {payload}")
        else:
            print("❌ 令牌验证失败 - 返回None")
            
    except Exception as e:
        print(f"❌ 令牌验证异常: {e}")
    
    # 3. 手动解析JWT
    print(f"\n3. 手动解析JWT...")
    try:
        from config import settings
        decoded = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        print(f"✅ 手动解析成功: {decoded}")
    except JWTError as e:
        print(f"❌ 手动解析失败: {e}")
    except Exception as e:
        print(f"❌ 解析异常: {e}")
    
    # 4. 测试受保护的API
    print(f"\n4. 测试受保护的API...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 测试获取当前用户信息
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        print(f"GET /api/v1/auth/me: {response.status_code}")
        if response.status_code == 200:
            print(f"✅ 用户信息: {response.json()}")
        else:
            print(f"❌ 错误: {response.text}")
            
        # 测试学校信息API
        response = requests.get(f"{BASE_URL}/api/v1/school/info", headers=headers)
        print(f"GET /api/v1/school/info: {response.status_code}")
        if response.status_code == 200:
            print(f"✅ 学校信息获取成功")
        else:
            print(f"❌ 错误: {response.text}")
            
    except Exception as e:
        print(f"❌ API测试失败: {e}")

if __name__ == "__main__":
    test_token_flow()