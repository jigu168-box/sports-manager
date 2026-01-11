#!/usr/bin/env python3
"""
测试密码验证
"""

import sqlite3
import hashlib
import sys
import os

# 添加backend目录到路径
sys.path.append(os.path.join(os.getcwd(), 'backend'))

def test_password_verification():
    """测试密码验证"""
    print("=== 测试密码验证 ===")
    
    try:
        # 1. 从数据库获取用户信息
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT username, hashed_password FROM users WHERE username = ?", ("admin",))
        user_data = cursor.fetchone()
        
        if not user_data:
            print("❌ 未找到admin用户")
            return
        
        username, stored_hash = user_data
        print(f"用户名: {username}")
        print(f"存储的哈希: {stored_hash}")
        
        conn.close()
        
        # 2. 测试密码验证
        password = "admin123"
        
        # 方法1: 直接SHA256验证
        sha256_hash = hashlib.sha256(password.encode()).hexdigest()
        print(f"计算的SHA256: {sha256_hash}")
        print(f"SHA256匹配: {sha256_hash == stored_hash}")
        
        # 方法2: 使用AuthService验证
        try:
            from auth import AuthService
            
            result = AuthService.verify_password(password, stored_hash)
            print(f"AuthService验证结果: {result}")
            
        except Exception as e:
            print(f"AuthService验证失败: {str(e)}")
        
        # 3. 测试bcrypt验证（如果可用）
        try:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            # 检查是否是bcrypt格式
            if stored_hash.startswith('$2b$'):
                bcrypt_result = pwd_context.verify(password, stored_hash)
                print(f"bcrypt验证结果: {bcrypt_result}")
            else:
                print("不是bcrypt格式的哈希")
                
        except Exception as e:
            print(f"bcrypt验证失败: {str(e)}")
        
        # 4. 手动实现验证逻辑
        print("\n=== 手动验证逻辑 ===")
        
        def manual_verify_password(plain_password: str, hashed_password: str) -> bool:
            """手动密码验证"""
            try:
                # 首先尝试SHA256
                sha256_hash = hashlib.sha256(plain_password.encode()).hexdigest()
                if sha256_hash == hashed_password:
                    return True
                
                # 如果是bcrypt格式，尝试bcrypt
                if hashed_password.startswith('$2b$'):
                    try:
                        from passlib.context import CryptContext
                        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                        return pwd_context.verify(plain_password, hashed_password)
                    except:
                        pass
                
                return False
            except Exception as e:
                print(f"手动验证错误: {e}")
                return False
        
        manual_result = manual_verify_password(password, stored_hash)
        print(f"手动验证结果: {manual_result}")
        
        if manual_result:
            print("✅ 密码验证成功")
        else:
            print("❌ 密码验证失败")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_password_verification()