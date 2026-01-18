"""修复大学年级数据 - 简化版"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("修复大学年级数据")
print("=" * 70)

# 步骤1：将"大学一年级"改为"大一大二"
print("\n步骤1：将'大学一年级'改为'大一大二'")
print("-" * 70)

cursor.execute("""
    UPDATE national_standard_items
    SET grade = '大一大二'
    WHERE grade = '大学一年级'
""")

print(f"✅ 更新了 {cursor.rowcount} 条记录")

# 步骤2：将"大学三年级"改为"大三大四"
print("\n步骤2：将'大学三年级'改为'大三大四'")
print("-" * 70)

cursor.execute("""
    UPDATE national_standard_items
    SET grade = '大三大四'
    WHERE grade = '大学三年级'
""")

print(f"✅ 更新了 {cursor.rowcount} 条记录")

# 步骤3：查看修复后的数据
print("\n步骤3：查看修复后的数据")
print("-" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n修复后的数据：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 步骤4：检查每个年级的项目列表
print("\n步骤4：检查每个年级的项目列表")
print("-" * 70)

for grade in ['大一大二', '大三大四']:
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

# 步骤5：检查"大学"记录
print("\n步骤5：检查单独的'大学'记录")
print("-" * 70)

cursor.execute("""
    SELECT id, gender, item_name
    FROM national_standard_items
    WHERE grade = '大学'
""")

rows = cursor.fetchall()
if rows:
    print(f"⚠️ 还有 {len(rows)} 条'大学'记录：")
    for row in rows:
        print(f"  ID: {row[0]}, {row[1]} {row[2]}")
    print("\n说明：这是大学阶段的BMI记录，大学阶段BMI不区分年级")
    print("建议：保留这条记录，或者为大一大二和大三大四分别创建BMI记录")
else:
    print("✅ 没有单独的'大学'记录")

# 提交更改
print("\n" + "=" * 70)
print("提交更改")
print("=" * 70)

conn.commit()
print("✅ 更改已提交")

conn.close()

print("\n" + "=" * 70)
print("修复完成")
print("=" * 70)
