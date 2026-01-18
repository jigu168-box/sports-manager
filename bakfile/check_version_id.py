#!/usr/bin/env python3
"""
检查数据库中的version_id分布
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== version_id分布 ===\n")

# 查询version_id分布
cursor.execute('SELECT version_id, COUNT(*) FROM national_standard_items GROUP BY version_id')
for row in cursor.fetchall():
    print(f"version_id={row[0]}: {row[1]}条记录")

print("\n=== 查看national_standard_versions表 ===\n")

# 查看版本表
cursor.execute('SELECT * FROM national_standard_versions')
columns = [desc[0] for desc in cursor.description]
print("字段:", columns)
print()

rows = cursor.fetchall()
if rows:
    for row in rows:
        data = dict(zip(columns, row))
        print(f"ID: {data['id']}")
        print(f"  版本名称: {data['version_name']}")
        print(f"  版本代码: {data['version_code']}")
        print(f"  是否默认: {data['is_default']}")
        print(f"  状态: {data['status']}")
        print()
else:
    print("版本表为空")

print("\n=== 历史记录 ===")
print("1. 最初导入数据时使用了version_id=1")
print("2. 后端API代码默认查询version_id=2")
print("3. 刚才我们将所有数据的version_id从1改为2")
print("4. 现在所有数据都是version_id=2")

conn.close()
