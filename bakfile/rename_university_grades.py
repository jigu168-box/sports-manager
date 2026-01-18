"""将大学年级改为更规范的名称"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("将大学年级改为更规范的名称")
print("=" * 70)

# 步骤1：查看当前数据
print("\n步骤1：查看当前数据")
print("-" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n修改前的数据：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 步骤2：将"大一大二"改为"大学一二年级"
print("\n步骤2：将'大一大二'改为'大学一二年级'")
print("-" * 70)

cursor.execute("""
    UPDATE national_standard_items
    SET grade = '大学一二年级'
    WHERE grade = '大一大二'
""")

print(f"✅ 更新了 {cursor.rowcount} 条记录")

# 步骤3：将"大三大四"改为"大学三四年级"
print("\n步骤3：将'大三大四'改为'大学三四年级'")
print("-" * 70)

cursor.execute("""
    UPDATE national_standard_items
    SET grade = '大学三四年级'
    WHERE grade = '大三大四'
""")

print(f"✅ 更新了 {cursor.rowcount} 条记录")

# 步骤4：查看修改后的数据
print("\n步骤4：查看修改后的数据")
print("-" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大学%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n修改后的数据：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 步骤5：检查每个年级的项目列表
print("\n步骤5：检查每个年级的项目列表")
print("-" * 70)

for grade in ['大学一二年级', '大学三四年级']:
    for gender in ['男', '女']:
        cursor.execute("""
            SELECT item_name
            FROM national_standard_items
            WHERE grade = ? AND gender = ?
            ORDER BY item_code
        """, (grade, gender))
        
        rows = cursor.fetchall()
        items = [row[0] for row in rows]
        print(f"\n{grade} {gender}生（{len(rows)}项）：{', '.join(items)}")

# 提交更改
print("\n" + "=" * 70)
print("提交更改")
print("=" * 70)

conn.commit()
print("✅ 更改已提交")

conn.close()

print("\n" + "=" * 70)
print("修改完成")
print("=" * 70)
