import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 删除version_id=1的数据（init_national_standards创建的）
print("删除version_id=1的测试项目...")
cursor.execute("DELETE FROM national_standard_items WHERE version_id = 1")
deleted_items = cursor.rowcount
print(f"已删除 {deleted_items} 条测试项目")

# 删除version_id=1的版本
print("删除version_id=1的版本...")
cursor.execute("DELETE FROM national_standard_versions WHERE id = 1")
print("已删除version_id=1")

# 确保version_id=2是唯一的默认版本
print("设置version_id=2为默认版本...")
cursor.execute("UPDATE national_standard_versions SET is_default = 1 WHERE id = 2")

conn.commit()

# 验证
cursor.execute("SELECT COUNT(*) FROM national_standard_items")
items_count = cursor.fetchone()[0]
print(f"\n当前测试项目总数: {items_count}")

cursor.execute("SELECT * FROM national_standard_versions")
versions = cursor.fetchall()
print(f"当前版本数: {len(versions)}")
for v in versions:
    print(f"  ID={v[0]}, 名称={v[1]}, 默认={v[8]}")

conn.close()
print("\n修复完成！")
