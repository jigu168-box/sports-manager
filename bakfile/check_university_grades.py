"""检查大学年级数据"""
import sqlite3
import json

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("检查大学年级数据详情")
print("=" * 70)

# 查询所有大学相关的数据
cursor.execute("""
    SELECT id, grade, gender, item_code, item_name
    FROM national_standard_items
    WHERE grade LIKE '大学%' OR grade LIKE '大%'
    ORDER BY grade, gender, item_code
""")

rows = cursor.fetchall()

print(f"\n找到 {len(rows)} 条大学相关记录\n")

# 按年级分组显示
current_grade = None
for row in rows:
    id, grade, gender, item_code, item_name = row
    
    if grade != current_grade:
        current_grade = grade
        print(f"\n{'=' * 70}")
        print(f"年级: {grade}")
        print('=' * 70)
    
    print(f"  [{gender}] {item_code}: {item_name} (ID: {id})")

# 统计每个年级的项目数
print("\n" + "=" * 70)
print("统计信息")
print("=" * 70)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as cnt
    FROM national_standard_items
    WHERE grade LIKE '大学%' OR grade LIKE '大%'
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

for row in cursor.fetchall():
    print(f"{row[0]:20s} {row[1]:4s} {row[2]:2d}项")

# 检查是否缺少大学二年级和大学四年级
print("\n" + "=" * 70)
print("问题分析")
print("=" * 70)

print("\n根据国家标准，大学应该有：")
print("  - 大学一年级（大一）")
print("  - 大学二年级（大二）")
print("  - 大学三年级（大三）")
print("  - 大学四年级（大四）")

print("\n当前数据库中有：")
cursor.execute("""
    SELECT DISTINCT grade
    FROM national_standard_items
    WHERE grade LIKE '大学%' OR grade LIKE '大%'
    ORDER BY grade
""")
for row in cursor.fetchall():
    print(f"  - {row[0]}")

print("\n⚠️ 发现的问题：")
print("  1. 缺少'大学二年级'和'大学四年级'的数据")
print("  2. 有'大一大二'和'大三大四'这样的合并年级")
print("  3. 有一个单独的'大学'年级（只有1项）")

print("\n建议：")
print("  - 检查国家标准文档，确认大学年级的正确分类")
print("  - 如果标准是按'大一大二'和'大三大四'分类，则当前数据正确")
print("  - 如果标准是按'大学一年级'到'大学四年级'分类，则需要补充数据")

conn.close()

print("\n" + "=" * 70)
print("检查完成")
print("=" * 70)
