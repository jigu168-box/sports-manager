"""为初中和高中女生添加BMI数据"""
import sqlite3
import json

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("为初中和高中女生添加BMI数据")
print("=" * 70)

# 获取version_id
cursor.execute("""
    SELECT version_id FROM national_standard_items
    WHERE item_code = 'bmi'
    LIMIT 1
""")

version_id = cursor.fetchone()[0]
print(f"\nversion_id: {version_id}")

# 女生BMI评分标准（从评分表文件获取）
female_bmi_standards = {
    '初中一年级': {
        "100": "14.8~21.7",
        "80": "≤14.7;21.8~24.4",
        "60": "≥24.5"
    },
    '初中二年级': {
        "100": "15.3~22.2",
        "80": "≤15.2;22.3~24.8",
        "60": "≥24.9"
    },
    '初中三年级': {
        "100": "16.0~22.6",
        "80": "≤15.9;22.7~25.1",
        "60": "≥25.2"
    },
    '高中一年级': {
        "100": "16.5~22.7",
        "80": "≤16.4;22.8~25.2",
        "60": "≥25.3"
    },
    '高中二年级': {
        "100": "16.9~23.2",
        "80": "≤16.8;23.3~25.4",
        "60": "≥25.5"
    },
    '高中三年级': {
        "100": "17.1~23.3",
        "80": "≤17.0;23.4~25.7",
        "60": "≥25.8"
    }
}

print("\n" + "=" * 70)
print("添加女生BMI记录")
print("=" * 70)

added_count = 0
skipped_count = 0

for grade, scoring_table_dict in female_bmi_standards.items():
    # 检查是否已存在
    cursor.execute("""
        SELECT id FROM national_standard_items
        WHERE grade = ? AND gender = '女' AND item_code = 'bmi'
    """, (grade,))
    
    existing = cursor.fetchone()
    
    if existing:
        print(f"\n{grade} 女生BMI 已存在 (ID: {existing[0]})")
        skipped_count += 1
    else:
        scoring_table = json.dumps(scoring_table_dict, ensure_ascii=False)
        
        print(f"\n添加: {grade} 女生BMI")
        print(f"  评分标准: {scoring_table}")
        
        cursor.execute("""
            INSERT INTO national_standard_items 
            (version_id, item_code, item_name, grade, gender, scoring_table)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (version_id, 'bmi', '体重指数(BMI)', grade, '女', scoring_table))
        
        print(f"  ✅ 已添加 (ID: {cursor.lastrowid})")
        added_count += 1

# 查看最终结果
print("\n" + "=" * 70)
print("最终结果")
print("=" * 70)

print(f"\n添加了 {added_count} 条记录")
print(f"跳过了 {skipped_count} 条记录（已存在）")

# 验证所有初中和高中年级的BMI数据
print("\n" + "=" * 70)
print("验证初中和高中BMI数据")
print("=" * 70)

grades = [
    '初中一年级', '初中二年级', '初中三年级',
    '高中一年级', '高中二年级', '高中三年级'
]

for grade in grades:
    cursor.execute("""
        SELECT gender, COUNT(*) as cnt
        FROM national_standard_items
        WHERE grade = ? AND item_code = 'bmi'
        GROUP BY gender
    """, (grade,))
    
    rows = cursor.fetchall()
    gender_dict = {row[0]: row[1] for row in rows}
    
    has_male = '男' in gender_dict
    has_female = '女' in gender_dict
    
    status = []
    if has_male:
        status.append("✅ 男")
    else:
        status.append("❌ 男")
    
    if has_female:
        status.append("✅ 女")
    else:
        status.append("❌ 女")
    
    print(f"{grade:15s}: {' '.join(status)}")

# 统计各年级项目数
print("\n" + "=" * 70)
print("初中和高中各年级项目数统计")
print("=" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '初中%' OR grade LIKE '高中%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

print("\n年级                性别  项目数")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]:15s}     {row[1]:4s}  {row[2]:2d}")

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
