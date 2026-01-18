"""为小学女生添加BMI数据"""
import sqlite3
import json

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("为小学女生添加BMI数据")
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
    '小学一年级': {
        "100": "13.3~17.3",
        "80": "≤13.2;17.4~19.2",
        "60": "≥19.3"
    },
    '小学二年级': {
        "100": "13.5~17.8",
        "80": "≤13.4;17.9~20.2",
        "60": "≥20.3"
    },
    '小学三年级': {
        "100": "13.6~18.6",
        "80": "≤13.5;18.7~21.1",
        "60": "≥21.2"
    },
    '小学四年级': {
        "100": "13.7~19.4",
        "80": "≤13.6;19.5~22.0",
        "60": "≥22.1"
    },
    '小学五年级': {
        "100": "13.8~20.5",
        "80": "≤13.7;20.6~22.9",
        "60": "≥23.0"
    },
    '小学六年级': {
        "100": "14.2~20.8",
        "80": "≤14.1;20.9~23.6",
        "60": "≥23.7"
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

# 验证所有小学年级的BMI数据
print("\n" + "=" * 70)
print("验证小学BMI数据")
print("=" * 70)

grades = ['小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级']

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
    
    print(f"\n{grade}: {' '.join(status)}")

# 统计各年级项目数
print("\n" + "=" * 70)
print("各年级项目数统计")
print("=" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '小学%'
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
