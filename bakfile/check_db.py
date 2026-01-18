import sqlite3

conn = sqlite3.connect('sports_teaching.db')
cursor = conn.cursor()

# 查看所有表
print("=== 数据库表列表 ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    print(table[0])

# 查找国家标准相关的表
print("\n=== 国家标准相关表 ===")
for table in tables:
    if 'national' in table[0].lower() or 'standard' in table[0].lower():
        print(f"\n表名: {table[0]}")
        cursor.execute(f"SELECT DISTINCT grade, gender FROM {table[0]} ORDER BY grade, gender")
        data = cursor.fetchall()
        print(f"年级和性别组合 ({len(data)} 条):")
        for row in data:
            print(f"  {row[0]} - {row[1]}")

conn.close()
