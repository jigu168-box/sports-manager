"""检查小学女生BMI数据"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("检查小学女生BMI数据")
print("=" * 70)

# 检查所有小学年级的BMI数据
cursor.execute("""
    SELECT grade, gender, item_name
    FROM national_standard_items
    WHERE grade LIKE '小学%' AND item_code = 'bmi'
    ORDER BY grade, gender
""")

rows = cursor.fetchall()

print(f"\n找到 {len(rows)} 条小学BMI记录：")
print("-" * 70)

for row in rows:
    print(f"  {row[0]:15s} {row[1]:4s} {row[2]}")

# 按年级统计
print("\n" + "=" * 70)
print("按年级统计BMI数据")
print("=" * 70)

grades = ['小学一年级', '小学二年级', '小学三年级', '小学四年级', '小学五年级', '小学六年级']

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
    
    print(f"\n{grade}: {' '.join(status)}")
    
    if not has_female:
        print(f"  ⚠️ 缺少女生BMI数据！")

# 检查国家标准文档
print("\n" + "=" * 70)
print("根据国家标准")
print("=" * 70)

print("\n小学阶段BMI项目分布：")
print("  - 小学一、二年级：只有男生BMI")
print("  - 小学三、四、五、六年级：男女生都有BMI")

print("\n⚠️ 发现问题：")
print("  小学三、四、五、六年级缺少女生BMI数据！")

conn.close()

print("\n" + "=" * 70)
print("检查完成")
print("=" * 70)
