#!/usr/bin/env python3
import sqlite3
import sys
from pathlib import Path

# 检查数据库文件
db_path = Path("sports_teaching.db")
if not db_path.exists():
    print("❌ 数据库文件不存在")
    sys.exit(1)

try:
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # 检查用户表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if not cursor.fetchone():
        print("❌ 用户表不存在")
        sys.exit(1)
    
    # 查询所有用户
    cursor.execute("SELECT username, real_name, role, status FROM users")
    users = cursor.fetchall()
    
    print(f"📊 数据库中共有 {len(users)} 个用户:")
    for user in users:
        print(f"  - 用户名: {user[0]}, 姓名: {user[1]}, 角色: {user[2]}, 状态: {user[3]}")
    
    conn.close()
    
except Exception as e:
    print(f"❌ 数据库查询失败: {e}")
    sys.exit(1)