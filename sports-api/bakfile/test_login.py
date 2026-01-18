#!/usr/bin/env python3
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import sqlite3
from auth import AuthService

# 检查数据库中的用户密码
db_path = Path("sports_teaching.db")
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

cursor.execute("SELECT username, hashed_password FROM users WHERE username = 'admin'")
user = cursor.fetchone()

if user:
    username, hashed_password = user
    print(f"用户名: {username}")
    print(f"存储的密码哈希: {hashed_password}")
    
    # 测试密码验证
    test_passwords = ["admin123", "admin", "123456"]
    
    for password in test_passwords:
        is_valid = AuthService.verify_password(password, hashed_password)
        print(f"密码 '{password}': {'✓ 正确' if is_valid else '❌ 错误'}")
else:
    print("❌ 未找到admin用户")

conn.close()