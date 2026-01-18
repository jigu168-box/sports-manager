import sqlite3

conn = sqlite3.connect('sports_teaching.db')
cursor = conn.cursor()

print("=== 国家标准版本 ===")
cursor.execute("SELECT id, version_name, version_code, is_default FROM national_standard_versions")
versions = cursor.fetchall()
for v in versions:
    print(f"ID: {v[0]}, 名称: {v[1]}, 代码: {v[2]}, 默认: {v[3]}")

print("\n=== 国家标准项目 ===")
cursor.execute("SELECT id, version_id, item_code, item_name, grade, gender FROM national_standard_items")
items = cursor.fetchall()
print(f"总数: {len(items)}")
for item in items:
    print(f"ID: {item[0]}, 版本ID: {item[1]}, 代码: {item[2]}, 名称: {item[3]}, 年级: {item[4]}, 性别: {item[5]}")

conn.close()
