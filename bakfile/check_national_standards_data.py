"""检查国家标准数据是否存在"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查national_standard_items表
print("=" * 70)
print("检查 national_standard_items 表")
print("=" * 70)

cursor.execute("SELECT COUNT(*) FROM national_standard_items")
count = cursor.fetchone()[0]
print(f"\n总记录数: {count}")

if count > 0:
    # 查看一些示例数据
    cursor.execute("""
        SELECT id, version_id, item_code, item_name, grade, gender, 
               SUBSTR(scoring_table, 1, 100) as scoring_preview
        FROM national_standard_items 
        LIMIT 5
    """)
    
    print("\n前5条记录:")
    print("-" * 70)
    for row in cursor.fetchall():
        print(f"ID: {row[0]}")
        print(f"  version_id: {row[1]}")
        print(f"  item_code: {row[2]}")
        print(f"  item_name: {row[3]}")
        print(f"  grade: {row[4]}")
        print(f"  gender: {row[5]}")
        print(f"  scoring_table: {row[6]}...")
        print()
    
    # 按年级和性别统计
    cursor.execute("""
        SELECT grade, gender, COUNT(*) as cnt
        FROM national_standard_items
        GROUP BY grade, gender
        ORDER BY grade, gender
    """)
    
    print("\n按年级和性别统计:")
    print("-" * 70)
    for row in cursor.fetchall():
        print(f"年级: {row[0]}, 性别: {row[1]}, 数量: {row[2]}")
    
    # 检查小学一年级男生的数据
    cursor.execute("""
        SELECT item_code, item_name, 
               SUBSTR(scoring_table, 1, 50) as scoring_preview
        FROM national_standard_items
        WHERE grade = '小学一年级' AND gender = '男'
    """)
    
    print("\n小学一年级男生的项目:")
    print("-" * 70)
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(f"{row[0]}: {row[1]}")
            print(f"  评分表: {row[2]}...")
    else:
        print("❌ 没有找到小学一年级男生的数据！")
else:
    print("\n❌ 表中没有数据！")

# 检查是否有大学年级的数据异常
print("\n" + "=" * 70)
print("检查大学年级数据")
print("=" * 70)

cursor.execute("""
    SELECT DISTINCT grade
    FROM national_standard_items
    WHERE grade LIKE '大学%'
    ORDER BY grade
""")

print("\n大学年级列表:")
print("-" * 70)
for row in cursor.fetchall():
    print(f"  {row[0]}")

# 检查每个大学年级的项目数
cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大学%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n大学年级项目统计:")
print("-" * 70)
for row in cursor.fetchall():
    print(f"  {row[0]} {row[1]}: {row[2]}项")

conn.close()

print("\n" + "=" * 70)
print("检查完成")
print("=" * 70)
