"""
检查仰卧起坐和引体向上的数据
验证小学三年级开始是否正确使用仰卧起坐而不是引体向上
"""

import sqlite3

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("检查仰卧起坐和引体向上数据")
print("=" * 80)

# 检查所有年级的仰卧起坐数据
print("\n1. 仰卧起坐数据（sit-up）：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE item_code LIKE '%sit%' OR item_name LIKE '%仰卧起坐%'
    ORDER BY 
        CASE grade
            WHEN '小学一年级' THEN 1
            WHEN '小学二年级' THEN 2
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
            WHEN '初中一年级' THEN 7
            WHEN '初中二年级' THEN 8
            WHEN '初中三年级' THEN 9
            WHEN '高中一年级' THEN 10
            WHEN '高中二年级' THEN 11
            WHEN '高中三年级' THEN 12
            WHEN '大学一年级' THEN 13
            WHEN '大学二年级' THEN 14
            WHEN '大学三年级' THEN 15
            WHEN '大学四年级' THEN 16
        END,
        gender
""")

situp_data = cursor.fetchall()
if situp_data:
    for row in situp_data:
        print(f"年级: {row[0]:<15} 性别: {row[1]:<5} 项目: {row[2]:<20} 代码: {row[3]}")
else:
    print("未找到仰卧起坐数据")

# 检查所有年级的引体向上数据
print("\n2. 引体向上数据（pull-up）：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE item_code LIKE '%pull%' OR item_name LIKE '%引体向上%'
    ORDER BY 
        CASE grade
            WHEN '小学一年级' THEN 1
            WHEN '小学二年级' THEN 2
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
            WHEN '初中一年级' THEN 7
            WHEN '初中二年级' THEN 8
            WHEN '初中三年级' THEN 9
            WHEN '高中一年级' THEN 10
            WHEN '高中二年级' THEN 11
            WHEN '高中三年级' THEN 12
            WHEN '大学一年级' THEN 13
            WHEN '大学二年级' THEN 14
            WHEN '大学三年级' THEN 15
            WHEN '大学四年级' THEN 16
        END,
        gender
""")

pullup_data = cursor.fetchall()
if pullup_data:
    for row in pullup_data:
        print(f"年级: {row[0]:<15} 性别: {row[1]:<5} 项目: {row[2]:<20} 代码: {row[3]}")
else:
    print("未找到引体向上数据")

# 检查小学三年级的所有项目
print("\n3. 小学三年级的所有项目：")
print("-" * 80)
cursor.execute("""
    SELECT item_code, item_name, gender
    FROM national_standard_items
    WHERE grade = '小学三年级'
    ORDER BY gender, item_code
""")

grade3_data = cursor.fetchall()
if grade3_data:
    for row in grade3_data:
        print(f"代码: {row[0]:<20} 项目: {row[1]:<20} 性别: {row[2]}")
else:
    print("未找到小学三年级数据")

# 统计各年级的项目数量
print("\n4. 各年级项目数量统计：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, COUNT(*) as count
    FROM national_standard_items
    GROUP BY grade, gender
    ORDER BY 
        CASE grade
            WHEN '小学一年级' THEN 1
            WHEN '小学二年级' THEN 2
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
            WHEN '初中一年级' THEN 7
            WHEN '初中二年级' THEN 8
            WHEN '初中三年级' THEN 9
            WHEN '高中一年级' THEN 10
            WHEN '高中二年级' THEN 11
            WHEN '高中三年级' THEN 12
            WHEN '大学一年级' THEN 13
            WHEN '大学二年级' THEN 14
            WHEN '大学三年级' THEN 15
            WHEN '大学四年级' THEN 16
        END,
        gender
""")

stats = cursor.fetchall()
print(f"{'年级':<15} {'性别':<5} {'项目数'}")
print("-" * 40)
for row in stats:
    print(f"{row[0]:<15} {row[1]:<5} {row[2]}")

# 检查是否有错误的数据
print("\n5. 潜在问题检查：")
print("-" * 80)

# 检查小学一二年级是否有仰卧起坐或引体向上
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade IN ('小学一年级', '小学二年级')
    AND (item_code LIKE '%sit%' OR item_code LIKE '%pull%' 
         OR item_name LIKE '%仰卧起坐%' OR item_name LIKE '%引体向上%')
""")

wrong_data = cursor.fetchall()
if wrong_data:
    print("⚠️ 发现问题：小学一二年级不应该有仰卧起坐或引体向上")
    for row in wrong_data:
        print(f"  年级: {row[0]}, 性别: {row[1]}, 项目: {row[2]}, 代码: {row[3]}")
else:
    print("✅ 小学一二年级没有仰卧起坐或引体向上（正确）")

# 检查小学三年级及以上是否有仰卧起坐
cursor.execute("""
    SELECT grade, gender, COUNT(*) as count
    FROM national_standard_items
    WHERE grade NOT IN ('小学一年级', '小学二年级')
    AND (item_code LIKE '%sit%' OR item_name LIKE '%仰卧起坐%')
    GROUP BY grade, gender
    ORDER BY 
        CASE grade
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
            WHEN '初中一年级' THEN 7
            WHEN '初中二年级' THEN 8
            WHEN '初中三年级' THEN 9
            WHEN '高中一年级' THEN 10
            WHEN '高中二年级' THEN 11
            WHEN '高中三年级' THEN 12
            WHEN '大学一年级' THEN 13
            WHEN '大学二年级' THEN 14
            WHEN '大学三年级' THEN 15
            WHEN '大学四年级' THEN 16
        END,
        gender
""")

situp_stats = cursor.fetchall()
print("\n仰卧起坐分布（小学三年级及以上）：")
if situp_stats:
    for row in situp_stats:
        print(f"  {row[0]:<15} {row[1]:<5} {row[2]} 项")
else:
    print("  ⚠️ 未找到仰卧起坐数据")

conn.close()

print("\n" + "=" * 80)
print("检查完成")
print("=" * 80)
