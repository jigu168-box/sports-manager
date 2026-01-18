"""
修复引体向上的错误数据
根据国家标准，小学阶段不应该有引体向上，应该是仰卧起坐
引体向上只在初中、高中、大学阶段的男生中出现
"""

import sqlite3

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("检查并修复引体向上错误数据")
print("=" * 80)

# 1. 检查小学阶段的引体向上数据
print("\n1. 检查小学阶段的引体向上数据：")
print("-" * 80)
cursor.execute("""
    SELECT id, grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE (item_code = 'pull_up' OR item_name LIKE '%引体向上%')
    AND grade LIKE '小学%'
    ORDER BY grade, gender
""")

wrong_pullup = cursor.fetchall()
if wrong_pullup:
    print(f"⚠️ 发现 {len(wrong_pullup)} 条错误数据（小学阶段不应该有引体向上）：")
    for row in wrong_pullup:
        print(f"  ID: {row[0]}, 年级: {row[1]}, 性别: {row[2]}, 项目: {row[3]}, 代码: {row[4]}")
    
    # 询问是否删除
    print("\n这些数据应该删除（小学阶段男生应该是仰卧起坐，不是引体向上）")
    confirm = input("是否删除这些错误数据？(yes/no): ")
    
    if confirm.lower() == 'yes':
        for row in wrong_pullup:
            cursor.execute("DELETE FROM national_standard_items WHERE id = ?", (row[0],))
        conn.commit()
        print(f"✅ 已删除 {len(wrong_pullup)} 条错误数据")
    else:
        print("❌ 取消删除")
else:
    print("✅ 小学阶段没有引体向上数据（正确）")

# 2. 检查小学三、四年级男生是否有仰卧起坐
print("\n2. 检查小学三、四年级男生的仰卧起坐数据：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade IN ('小学三年级', '小学四年级')
    AND gender = '男'
    AND (item_code = 'sit_up' OR item_name LIKE '%仰卧起坐%')
    ORDER BY grade
""")

situp_data = cursor.fetchall()
if situp_data:
    print("✅ 找到以下仰卧起坐数据：")
    for row in situp_data:
        print(f"  年级: {row[0]}, 性别: {row[1]}, 项目: {row[2]}, 代码: {row[3]}")
else:
    print("⚠️ 小学三、四年级男生缺少仰卧起坐数据")
    print("需要添加仰卧起坐数据")

# 3. 检查初中及以上男生的引体向上
print("\n3. 检查初中及以上男生的引体向上数据：")
print("-" * 80)
cursor.execute("""
    SELECT grade, COUNT(*) as count
    FROM national_standard_items
    WHERE (item_code = 'pull_up' OR item_name LIKE '%引体向上%')
    AND gender = '男'
    AND grade NOT LIKE '小学%'
    GROUP BY grade
    ORDER BY 
        CASE grade
            WHEN '初中一年级' THEN 1
            WHEN '初中二年级' THEN 2
            WHEN '初中三年级' THEN 3
            WHEN '高中一年级' THEN 4
            WHEN '高中二年级' THEN 5
            WHEN '高中三年级' THEN 6
            WHEN '大学一年级' THEN 7
            WHEN '大学二年级' THEN 8
            WHEN '大学三年级' THEN 9
            WHEN '大学四年级' THEN 10
        END
""")

pullup_stats = cursor.fetchall()
if pullup_stats:
    print("✅ 引体向上数据分布（初中及以上男生）：")
    for row in pullup_stats:
        print(f"  {row[0]}: {row[1]} 条")
else:
    print("⚠️ 未找到初中及以上男生的引体向上数据")

# 4. 最终统计
print("\n4. 修复后的数据统计：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, COUNT(*) as count
    FROM national_standard_items
    WHERE grade LIKE '小学%'
    GROUP BY grade, gender
    ORDER BY 
        CASE grade
            WHEN '小学一年级' THEN 1
            WHEN '小学二年级' THEN 2
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
        END,
        gender
""")

stats = cursor.fetchall()
print(f"{'年级':<15} {'性别':<5} {'项目数'}")
print("-" * 40)
for row in stats:
    print(f"{row[0]:<15} {row[1]:<5} {row[2]}")

conn.close()

print("\n" + "=" * 80)
print("检查完成")
print("=" * 80)
