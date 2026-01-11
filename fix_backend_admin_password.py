#!/usr/bin/env python3
"""
修复后端数据库中的管理员密码
"""

import sqlite3
import hashlib

def fix_backend_admin_password():
    """修复后端数据库中的管理员密码"""
    print("=== 修复后端数据库中的管理员密码 ===")
    
    try:
        # 使用SHA256生成密码哈希
        password = "admin123"
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        print(f"密码: {password}")
        print(f"SHA256哈希: {hashed_password}")
        
        # 连接后端数据库
        conn = sqlite3.connect('backend/sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查当前admin用户
        cursor.execute("SELECT id, username, hashed_password FROM users WHERE username = ?", ("admin",))
        current_user = cursor.fetchone()
        
        if current_user:
            print(f"当前admin用户:")
            print(f"  ID: {current_user[0]}")
            print(f"  用户名: {current_user[1]}")
            print(f"  当前哈希: {current_user[2]}")
        
        # 更新admin用户的密码
        cursor.execute(
            "UPDATE users SET hashed_password = ? WHERE username = ?",
            (hashed_password, "admin")
        )
        
        # 检查是否更新成功
        if cursor.rowcount > 0:
            print(f"✅ 成功更新 {cursor.rowcount} 个用户的密码")
        else:
            print("❌ 没有找到admin用户，创建新用户")
            
            # 如果没有admin用户，创建一个
            cursor.execute(
                """INSERT INTO users (username, email, hashed_password, real_name, role, status, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))""",
                ("admin", "admin@school.com", hashed_password, "系统管理员", "admin", "active")
            )
            print("✅ 创建了新的admin用户")
        
        conn.commit()
        
        # 验证更新后的用户
        cursor.execute("SELECT id, username, hashed_password, role, status FROM users WHERE username = ?", ("admin",))
        updated_user = cursor.fetchone()
        
        if updated_user:
            print(f"✅ 更新后的用户信息:")
            print(f"   ID: {updated_user[0]}")
            print(f"   用户名: {updated_user[1]}")
            print(f"   新哈希: {updated_user[2]}")
            print(f"   角色: {updated_user[3]}")
            print(f"   状态: {updated_user[4]}")
        
        conn.close()
        
        # 验证密码哈希
        test_hash = hashlib.sha256(password.encode()).hexdigest()
        if test_hash == hashed_password:
            print("✅ 密码哈希验证成功")
            print("\n现在可以使用以下凭据登录:")
            print("用户名: admin")
            print("密码: admin123")
        else:
            print("❌ 密码哈希验证失败")
        
    except Exception as e:
        print(f"❌ 修复失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_backend_admin_password()