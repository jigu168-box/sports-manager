#!/usr/bin/env python3
"""
详细检查管理员用户
"""

import sqlite3

def check_admin_users_detailed():
    """详细检查管理员用户"""
    print("=== 详细检查管理员用户 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 查询所有admin用户
        cursor.execute('SELECT id, username, hashed_password, real_name, role, status FROM users WHERE username = ?', ('admin',))
        users = cursor.fetchall()
        
        print(f"找到 {len(users)} 个admin用户:")
        for user in users:
            print(f"ID: {user[0]}")
            print(f"用户名: {user[1]}")
            print(f"密码哈希: {user[2]}")
            print(f"真实姓名: {user[3]}")
            print(f"角色: {user[4]}")
            print(f"状态: {user[5]}")
            print("-" * 40)
        
        # 查询所有用户
        cursor.execute('SELECT id, username, role FROM users ORDER BY id')
        all_users = cursor.fetchall()
        
        print(f"\n所有用户 ({len(all_users)} 个):")
        for user in all_users:
            print(f"ID: {user[0]:2d} | 用户名: {user[1]:20s} | 角色: {user[2]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查失败: {str(e)}")

if __name__ == "__main__":
    check_admin_users_detailed()