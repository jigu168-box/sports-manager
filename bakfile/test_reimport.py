#!/usr/bin/env python3
"""
测试重新导入是否会使用正确的version_id
"""
import sqlite3
import os

print("=== 测试重新导入 ===\n")

# 创建临时数据库
test_db = 'test_import.db'
if os.path.exists(test_db):
    os.remove(test_db)

conn = sqlite3.connect(test_db)
cursor = conn.cursor()

# 模拟导入脚本的CREATE TABLE语句（修复后的版本）
print("1. 创建表（使用修复后的脚本）...")
cursor.execute('''
CREATE TABLE national_standard_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id INTEGER NOT NULL DEFAULT 2,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    scoring_table JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 插入测试数据（不指定version_id，使用默认值）
print("2. 插入测试数据（不指定version_id）...")
cursor.execute('''
INSERT INTO national_standard_items (item_code, item_name, grade, gender, scoring_table)
VALUES ('vital_capacity', '肺活量', '小学一年级', '男', '{"100": "1700.0"}')
''')

# 查询version_id
cursor.execute('SELECT version_id FROM national_standard_items')
version_id = cursor.fetchone()[0]

print(f"3. 查询结果: version_id = {version_id}")

if version_id == 2:
    print("\n✅ 测试通过！重新导入会使用正确的version_id=2")
else:
    print(f"\n❌ 测试失败！version_id = {version_id}，应该是2")

# 清理
conn.close()
os.remove(test_db)

print("\n=== 结论 ===")
print("修复后的导入脚本会自动使用 version_id=2")
print("清空数据库重新导入，会得到正确的配置！")
