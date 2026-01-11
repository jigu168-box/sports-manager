#!/usr/bin/env python3
"""
直接测试认证功能
"""

import sys
import os

# 添加backend目录到路径
sys.path.append(os.path.join(os.getcwd(), 'backend'))

def test_direct_auth():
    """直接测试认证功能"""
    print("=== 直接测试认证功能 ===")
    
    try:
        # 导入必要的模块
        from database import SessionLocal
        from crud import user_crud
        
        # 创建数据库会话
        db = SessionLocal()
        
        # 测试用户认证
        username = "admin"
        password = "admin123"
        
        print(f"测试用户: {username}")
        print(f"测试密码: {password}")
        
        # 1. 先获取用户
        user = user_crud.get_user_by_username(db, username)
        if user:
            print(f"✅ 找到用户: {user.username}")
            print(f"用户ID: {user.id}")
            print(f"用户角色: {user.role}")
            print(f"密码哈希: {user.hashed_password}")
        else:
            print("❌ 未找到用户")
            db.close()
            return
        
        # 2. 测试密码验证
        from auth import AuthService
        
        print("\n=== 测试密码验证 ===")
        
        # 直接调用验证函数
        verify_result = AuthService.verify_password(password, user.hashed_password)
        print(f"AuthService.verify_password结果: {verify_result}")
        
        # 3. 测试完整的认证流程
        print("\n=== 测试完整认证流程 ===")
        
        auth_user = user_crud.authenticate_user(db, username, password)
        if auth_user:
            print(f"✅ 认证成功: {auth_user.username}")
            
            # 创建令牌
            from datetime import timedelta
            access_token = AuthService.create_access_token(
                data={"sub": str(auth_user.id)}, 
                expires_delta=timedelta(minutes=30)
            )
            print(f"✅ 令牌创建成功: {access_token[:50]}...")
            
        else:
            print("❌ 认证失败")
        
        db.close()
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_direct_auth()