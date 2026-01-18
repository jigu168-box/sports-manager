"""检查所有年级女生BMI数据"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("检查所有年级女生BMI数据")
print("=" * 70)

# 检查所有年级的BMI数据
cursor.execute("""
    SELECT grade, gender, item_name
    FROM national_standard_items
    WHERE item_code = 'bmi'
    ORDER BY 
        CASE 
            WHEN grade LIKE '小学%' THEN 1
            WHEN grade LIKE '初中%' THEN 2
            WHEN grade LIKE '高中%' THEN 3
            WHEN grade LIKE '大%' THEN 4
            ELSE 5
        END,
        grade, gender
""")

rows = cursor.fetchall()

print(f"\n找到 {len(rows)} 条BMI记录：")
print("-" * 70)

current_stage = None
for row in rows:
    grade = row[0]
    
    # 判断学段
    if grade.startswith('小学'):
        stage = '小学'
    elif grade.startswith('初中'):
        stage = '初中'
    elif grade.startswith('高中'):
        stage = '高中'
    elif grade.startswith('大'):
        stage = '大学'
    else:
        stage = '其他'
    
    if stage != current_stage:
        current_stage = stage
        print(f"\n【{stage}阶段】")
        print("-" * 70)
    
    print(f"  {row[0]:15s} {row[1]:4s} {row[2]}")

# 按年级统计
print("\n" + "=" * 70)
print("按年级统计BMI数据")
print("=" * 70)

grades = [
    '小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级',
    '初中一年级', '初中二年级', '初中三年级',
    '高中一年级', '高中二年级', '高中三年级',
    '大学一二年级', '大学三四年级'
]

missing_female = []

for grade in grades:
    cursor.execute("""
        SELECT gender, item_name
        FROM national_standard_items
        WHERE grade = ? AND item_code = 'bmi'
    """, (grade,))
    
    rows = cursor.fetchall()
    
    has_male = any(r[0] == '男' for r in rows)
    has_female = any(r[0] == '女' for r in rows)
    
    status = []
    if has_male:
        status.append("✅ 男")
    else:
        status.append("❌ 男")
    
    if has_female:
        status.append("✅ 女")
    else:
        status.append("❌ 女")
        missing_female.append(grade)
    
    print(f"{grade:15s}: {' '.join(status)}")

# 总结缺失情况
print("\n" + "=" * 70)
print("缺失女生BMI数据的年级")
print("=" * 70)

if missing_female:
    print(f"\n⚠️ 共有 {len(missing_female)} 个年级缺少女生BMI数据：")
    for grade in missing_female:
        print(f"  - {grade}")
else:
    print("\n✅ 所有年级都有女生BMI数据")

# 检查国家标准文档
print("\n" + "=" * 70)
print("根据国家标准")
print("=" * 70)

print("\n女生BMI项目分布：")
print("  - 小学一年级至大学：所有年级女生都应该有BMI")

conn.close()

print("\n" + "=" * 70)
print("检查完成")
print("=" * 70)
