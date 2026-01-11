#!/usr/bin/env python3
import sqlite3
import sys
from pathlib import Path

# 检查数据库表结构
db_path = Path("sports_teaching.db")
if not db_path.exists():
    print("❌ 数据库文件不存在")
    sys.exit(1)

try:
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    # 检查classes表结构
    cursor.execute("PRAGMA table_info(classes)")
    columns = cursor.fetchall()
    
    print("📊 classes表结构:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'} {'PRIMARY KEY' if col[5] else ''}")
    
    # 检查是否有class_code列
    has_class_code = any(col[1] == 'class_code' for col in columns)
    print(f"\n🔍 class_code列存在: {'✅' if has_class_code else '❌'}")
    
    if not has_class_code:
        print("\n需要添加class_code列到classes表")
    
    conn.close()
    
except Exception as e:
    print(f"❌ 数据库查询失败: {e}")
    sys.exit(1)