#!/usr/bin/env python3
"""
直接测试登录端点
"""

import sys
import os

# 添加backend目录到路径
sys.path.append(os.path.join(os.getcwd(), 'backend'))

def test_login_endpoint_direct():
    """直接测试登录端点逻辑"""
    print("=== 直接测试登录端点逻辑 ===")
    
    try:
        # 导入必要的模块
        from database import SessionLocal
        from crud import user_crud
        from auth import AuthService
        from datetime import timedelta
        
        # 模拟登录请求数据
        class MockLoginRequest:
            def __init__(self, username, password):
                self.username = username
                self.password = password
        
        login_data = MockLoginRequest("admin", "admin123")
        db = SessionLocal()
        
        print(f"登录请求: {login_data.username}")
        
        # 验证用户 - 这是登录端点中的逻辑
        user = user_crud.authenticate_user(db, login_data.username, login_data.password)
        if not user:
            print("用户认证失败")
            db.close()
            return
        
        print(f"用户认证成功: {user.username}")
        
        # 创建访问令牌
        access_token_expires = timedelta(minutes=30)
        access_token = AuthService.create_access_token(
            data={"sub": str(user.id)}, expires_delta=access_token_expires
        )
        
        print("令牌创建成功")
        
        # 返回令牌和用户信息
        result = {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": 1800,  # 30分钟
            "user_info": {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
                "status": user.status.value if hasattr(user.status, 'value') else str(user.status)
            }
        }
        
        print("✅ 登录逻辑测试成功")
        print(f"用户信息: {result['user_info']}")
        print(f"令牌: {access_token[:50]}...")
        
        db.close()
        
        # 现在测试实际的HTTP请求
        print("\n=== 测试实际HTTP请求 ===")
        
        import requests
        import json
        
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_request_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_request_data, timeout=5)
        print(f"HTTP状态码: {response.status_code}")
        print(f"HTTP响应: {response.text}")
        
        if response.status_code == 200:
            print("✅ HTTP登录成功")
        else:
            print("❌ HTTP登录失败")
            
            # 检查后端日志
            print("\n请检查后端日志以获取更多信息")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_login_endpoint_direct()