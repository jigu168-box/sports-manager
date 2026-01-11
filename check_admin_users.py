#!/usr/bin/env python3
"""
检查管理员用户
"""

import sqlite3

def check_admin_users():
    """检查管理员用户"""
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 检查用户表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if not cursor.fetchone():
        print("用户表不存在")
        conn.close()
        return
    
    # 查询所有用户
    cursor.execute('SELECT id, username, role, status FROM users')
    users = cursor.fetchall()
    
    print(f"数据库中有 {len(users)} 个用户:")
    print("ID | 用户名 | 角色 | 状态")
    print("-" * 30)
    
    admin_users = []
    for user in users:
        user_id, username, role, status = user
        print(f"{user_id:2d} | {username:8s} | {role:6s} | {status}")
        if role == 'admin':
            admin_users.append(user)
    
    print(f"\n管理员用户: {len(admin_users)} 个")
    
    conn.close()
    return admin_users

if __name__ == "__main__":
    check_admin_users()