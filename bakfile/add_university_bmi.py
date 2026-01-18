"""为大学阶段添加BMI数据"""
import sqlite3
import json

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("为大学阶段添加BMI数据")
print("=" * 70)

# 获取当前"大学"男生BMI记录
cursor.execute("""
    SELECT version_id, scoring_table
    FROM national_standard_items
    WHERE grade = '大学' AND gender = '男' AND item_code = 'bmi'
""")

male_bmi = cursor.fetchone()
if not male_bmi:
    print("❌ 未找到大学男生BMI记录")
    conn.close()
    exit(1)

version_id = male_bmi[0]
male_scoring_table = male_bmi[1]

print(f"\n找到大学男生BMI记录：")
print(f"  version_id: {version_id}")
print(f"  scoring_table: {male_scoring_table}")

# 女生BMI评分标准（从评分表文件获取）
female_scoring_table = json.dumps({
    "100": "17.2~23.9",
    "80": "≤17.1;24.0~27.9",
    "60": "≥28.0"
}, ensure_ascii=False)

print(f"\n女生BMI评分标准：")
print(f"  scoring_table: {female_scoring_table}")

# 为大一大二和大三大四添加BMI记录
grades = ['大一大二', '大三大四']
genders = [('男', male_scoring_table), ('女', female_scoring_table)]

print("\n" + "=" * 70)
print("添加BMI记录")
print("=" * 70)

for grade in grades:
    for gender, scoring_table in genders:
        # 检查是否已存在
        cursor.execute("""
            SELECT id FROM national_standard_items
            WHERE grade = ? AND gender = ? AND item_code = 'bmi'
        """, (grade, gender))
        
        existing = cursor.fetchone()
        if existing:
            print(f"\n{grade} {gender} BMI 已存在 (ID: {existing[0]})")
        else:
            print(f"\n添加: {grade} {gender} BMI")
            cursor.execute("""
                INSERT INTO national_standard_items 
                (version_id, item_code, item_name, grade, gender, scoring_table)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (version_id, 'bmi', '体重指数(BMI)', grade, gender, scoring_table))
            print(f"  ✅ 已添加 (ID: {cursor.lastrowid})")

# 删除原来的"大学"男生BMI记录
print("\n" + "=" * 70)
print("删除原'大学'男生BMI记录")
print("=" * 70)

cursor.execute("""
    DELETE FROM national_standard_items
    WHERE grade = '大学' AND gender = '男' AND item_code = 'bmi'
""")

print(f"✅ 已删除 {cursor.rowcount} 条记录")

# 查看最终结果
print("\n" + "=" * 70)
print("最终结果")
print("=" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n大学阶段项目统计：")
for row in cursor.fetchall():
    print(f"  {row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 检查每个年级的项目列表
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
        print(f"\n{grade} {gender}生（{len(rows)}项）：")
        for item in items:
            print(f"  - {item}")

# 提交更改
print("\n" + "=" * 70)
print("提交更改")
print("=" * 70)

conn.commit()
print("✅ 更改已提交")

conn.close()

print("\n" + "=" * 70)
print("完成")
print("=" * 70)
