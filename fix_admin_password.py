#!/usr/bin/env python3
"""
修复管理员密码
"""

import sqlite3
from passlib.context import CryptContext

def fix_admin_password():
    """修复管理员密码"""
    print("=== 修复管理员密码 ===")
    
    try:
        # 创建密码上下文
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # 生成正确的bcrypt密码哈希
        password = "admin123"
        hashed_password = pwd_context.hash(password)
        
        print(f"新密码哈希: {hashed_password}")
        
        # 连接数据库
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 更新admin用户的密码
        cursor.execute(
            "UPDATE users SET hashed_password = ? WHERE username = ?",
            (hashed_password, "admin")
        )
        
        # 检查是否更新成功
        if cursor.rowcount > 0:
            print(f"✅ 成功更新 {cursor.rowcount} 个用户的密码")
        else:
            print("❌ 没有找到admin用户")
        
        conn.commit()
        conn.close()
        
        # 验证密码
        print("\n=== 验证密码 ===")
        test_password = pwd_context.verify(password, hashed_password)
        print(f"密码验证结果: {test_password}")
        
        if test_password:
            print("✅ 密码修复成功")
            print("现在可以使用以下凭据登录:")
            print("用户名: admin")
            print("密码: admin123")
        else:
            print("❌ 密码验证失败")
        
    except Exception as e:
        print(f"❌ 修复失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_admin_password()