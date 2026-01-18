"""修复大学年级数据"""
import sqlite3
import json

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("修复大学年级数据")
print("=" * 70)

# 步骤1：查看当前数据
print("\n步骤1：查看当前数据")
print("-" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大学%' OR grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n修复前的数据：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 步骤2：将"大学一年级"改为"大一大二"
print("\n步骤2：将'大学一年级'改为'大一大二'")
print("-" * 70)

cursor.execute("""
    SELECT id, item_code, item_name, gender
    FROM national_standard_items
    WHERE grade = '大学一年级'
""")

rows = cursor.fetchall()
print(f"找到 {len(rows)} 条'大学一年级'记录")

for row in rows:
    print(f"  更新: {row[3]} {row[2]} (ID: {row[0]})")
    cursor.execute("""
        UPDATE national_standard_items
        SET grade = '大一大二'
        WHERE id = ?
    """, (row[0],))

# 步骤3：将"大学三年级"改为"大三大四"
print("\n步骤3：将'大学三年级'改为'大三大四'")
print("-" * 70)

cursor.execute("""
    SELECT id, item_code, item_name, gender
    FROM national_standard_items
    WHERE grade = '大学三年级'
""")

rows = cursor.fetchall()
print(f"找到 {len(rows)} 条'大学三年级'记录")

for row in rows:
    print(f"  更新: {row[3]} {row[2]} (ID: {row[0]})")
    cursor.execute("""
        UPDATE national_standard_items
        SET grade = '大三大四'
        WHERE id = ?
    """, (row[0],))

# 步骤4：处理单独的"大学"记录（BMI）
print("\n步骤4：处理单独的'大学'记录（BMI）")
print("-" * 70)

cursor.execute("""
    SELECT id, item_code, item_name, gender, scoring_table, version_id
    FROM national_standard_items
    WHERE grade = '大学'
""")

rows = cursor.fetchall()
if rows:
    print(f"找到 {len(rows)} 条'大学'记录：")
    for row in rows:
        print(f"  ID: {row[0]}, {row[3]} {row[2]} ({row[1]})")
        print(f"  评分表: {row[4][:100]}...")
        
        # BMI在大学阶段不区分年级，但为了数据一致性，
        # 我们需要为大一大二和大三大四都创建BMI记录
        if row[1] == 'bmi':
            print(f"\n  处理BMI记录：")
            print(f"    - 为'大一大二'创建BMI记录")
            print(f"    - 为'大三大四'创建BMI记录")
            print(f"    - 删除原'大学'记录")
            
            # 为大一大二创建BMI记录（男女）
            for gender in ['男', '女']:
                # 检查是否已存在
                cursor.execute("""
                    SELECT id FROM national_standard_items
                    WHERE grade = '大一大二' AND gender = ? AND item_code = 'bmi'
                """, (gender,))
                
                if not cursor.fetchone():
                    # 获取对应性别的评分表
                    if gender == '男':
                        scoring_table = row[4]  # 使用当前记录的评分表
                    else:
                        # 需要从女生BMI表获取
                        cursor.execute("""
                            SELECT scoring_table FROM national_standard_items
                            WHERE item_code = 'bmi' AND gender = '女' AND grade LIKE '小学%'
                            LIMIT 1
                        """)
                        female_bmi = cursor.fetchone()
                        if female_bmi:
                            # 这里应该使用大学女生的BMI标准，暂时跳过
                            print(f"    ⚠️ 需要女生BMI标准，暂时跳过")
                            continue
                    
                    print(f"    创建: 大一大二 {gender} BMI")
                    # 暂不执行，等待确认
                    # cursor.execute("""
                    #     INSERT INTO national_standard_items 
                    #     (version_id, item_code, item_name, grade, gender, scoring_table)
                    #     VALUES (?, ?, ?, ?, ?, ?)
                    # """, (row[5], 'bmi', '体重指数(BMI)', '大一大二', gender, scoring_table))
            
            # 为大三大四创建BMI记录（男女）
            for gender in ['男', '女']:
                cursor.execute("""
                    SELECT id FROM national_standard_items
                    WHERE grade = '大三大四' AND gender = ? AND item_code = 'bmi'
                """, (gender,))
                
                if not cursor.fetchone():
                    print(f"    创建: 大三大四 {gender} BMI")
                    # 暂不执行，等待确认
            
            # 删除原记录
            # cursor.execute("DELETE FROM national_standard_items WHERE id = ?", (row[0],))
else:
    print("没有找到单独的'大学'记录")

# 步骤5：查看修复后的数据
print("\n步骤5：查看修复后的数据")
print("-" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大学%' OR grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n修复后的数据：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 步骤6：检查每个年级的项目列表
print("\n步骤6：检查每个年级的项目列表")
print("-" * 70)

for grade in ['大一大二', '大三大四']:
    for gender in ['男', '女']:
        cursor.execute("""
            SELECT item_code, item_name
            FROM national_standard_items
            WHERE grade = ? AND gender = ?
            ORDER BY item_code
        """, (grade, gender))
        
        rows = cursor.fetchall()
        print(f"\n{grade} {gender}生（{len(rows)}项）：")
        for row in rows:
            print(f"  - {row[1]} ({row[0]})")

# 提交更改
print("\n" + "=" * 70)
print("是否提交更改？")
print("=" * 70)
print("\n请检查上面的修复结果，如果正确，请手动提交更改")
print("如果要提交，请取消下面的注释：")
print("# conn.commit()")
print("\n如果不提交，更改将被回滚")

# 暂不提交，等待确认
# conn.commit()
# print("\n✅ 更改已提交")

conn.rollback()
print("\n⚠️ 更改已回滚（未提交）")

conn.close()

print("\n" + "=" * 70)
print("修复完成")
print("=" * 70)
