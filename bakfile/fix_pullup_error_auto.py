"""
自动修复引体向上的错误数据
"""

import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("自动修复引体向上错误数据")
print("=" * 80)

# 1. 删除小学阶段的引体向上数据
print("\n步骤1: 删除小学阶段的引体向上数据")
print("-" * 80)
cursor.execute("""
    SELECT id, grade, gender, item_name
    FROM national_standard_items
    WHERE (item_code = 'pull_up' OR item_name LIKE '%引体向上%')
    AND grade LIKE '小学%'
""")

wrong_data = cursor.fetchall()
if wrong_data:
    print(f"发现 {len(wrong_data)} 条错误数据：")
    for row in wrong_data:
        print(f"  删除: ID={row[0]}, {row[1]} {row[2]} - {row[3]}")
        cursor.execute("DELETE FROM national_standard_items WHERE id = ?", (row[0],))
    conn.commit()
    print(f"✅ 已删除 {len(wrong_data)} 条错误数据")
else:
    print("✅ 没有需要删除的数据")

# 2. 检查小学三、四年级男生是否有仰卧起坐
print("\n步骤2: 检查小学三、四年级男生的仰卧起坐")
print("-" * 80)

grades_to_check = ['小学三年级', '小学四年级']
for grade in grades_to_check:
    cursor.execute("""
        SELECT id, item_name
        FROM national_standard_items
        WHERE grade = ?
        AND gender = '男'
        AND (item_code = 'sit_up' OR item_name LIKE '%仰卧起坐%')
    """, (grade,))
    
    existing = cursor.fetchone()
    if existing:
        print(f"✅ {grade} 男生已有仰卧起坐数据 (ID: {existing[0]})")
    else:
        print(f"⚠️ {grade} 男生缺少仰卧起坐数据，需要添加")
        
        # 从女生的仰卧起坐数据复制评分表
        cursor.execute("""
            SELECT scoring_table, version_id
            FROM national_standard_items
            WHERE grade = ?
            AND gender = '女'
            AND (item_code = 'sit_up' OR item_name LIKE '%仰卧起坐%')
        """, (grade,))
        
        female_data = cursor.fetchone()
        if female_data:
            # 这里应该使用男生的评分标准，但暂时先标记需要手动添加
            print(f"  ℹ️ 找到了女生的仰卧起坐数据，但男生需要不同的评分标准")
            print(f"  ℹ️ 需要手动添加{grade}男生的仰卧起坐评分标准")

# 3. 最终统计
print("\n步骤3: 修复后的统计")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, 
           GROUP_CONCAT(item_name, ', ') as items,
           COUNT(*) as count
    FROM national_standard_items
    WHERE grade IN ('小学三年级', '小学四年级')
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

stats = cursor.fetchall()
for row in stats:
    print(f"\n{row[0]} - {row[1]}生 ({row[3]}个项目):")
    print(f"  {row[2]}")

conn.close()

print("\n" + "=" * 80)
print("修复完成")
print("=" * 80)
print("\n注意事项：")
print("1. 已删除小学阶段的引体向上数据")
print("2. 小学三、四年级男生需要添加仰卧起坐数据")
print("3. 需要从国家标准文档中获取正确的男生仰卧起坐评分标准")
