"""
检查耐力跑项目的数据
验证各年级的耐力跑项目是否正确
"""

import sqlite3

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("检查耐力跑项目数据")
print("=" * 80)

# 1. 检查所有耐力跑相关项目
print("\n1. 所有耐力跑相关项目：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE item_code LIKE '%run%' 
    AND item_code NOT IN ('run_50m')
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

all_runs = cursor.fetchall()
if all_runs:
    for row in all_runs:
        print(f"年级: {row[0]:<15} 性别: {row[1]:<5} 项目: {row[2]:<20} 代码: {row[3]}")
else:
    print("未找到耐力跑数据")

# 2. 检查小学五、六年级的50米×8往返跑
print("\n2. 小学五、六年级的50米×8往返跑：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade IN ('小学五年级', '小学六年级')
    AND (item_code LIKE '%8%' OR item_name LIKE '%往返%' OR item_name LIKE '%8%')
    ORDER BY grade, gender
""")

run_8x50 = cursor.fetchall()
if run_8x50:
    print("找到50米×8往返跑数据：")
    for row in run_8x50:
        print(f"  {row[0]} {row[1]} - {row[2]} ({row[3]})")
else:
    print("⚠️ 未找到50米×8往返跑数据")

# 3. 检查小学阶段的1000米/800米跑
print("\n3. 小学阶段的1000米/800米跑（不应该存在）：")
print("-" * 80)
cursor.execute("""
    SELECT id, grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade LIKE '小学%'
    AND (item_code IN ('run_1000m', 'run_800m') 
         OR item_name LIKE '%1000%' 
         OR item_name LIKE '%800%')
    ORDER BY grade, gender
""")

wrong_runs = cursor.fetchall()
if wrong_runs:
    print(f"⚠️ 发现 {len(wrong_runs)} 条错误数据（小学不应该有1000米/800米跑）：")
    for row in wrong_runs:
        print(f"  ID: {row[0]}, {row[1]} {row[2]} - {row[3]} ({row[4]})")
else:
    print("✅ 小学阶段没有1000米/800米跑（正确）")

# 4. 检查初中及以上的1000米/800米跑
print("\n4. 初中及以上的1000米/800米跑：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade NOT LIKE '小学%'
    AND (item_code IN ('run_1000m', 'run_800m') 
         OR item_name LIKE '%1000%' 
         OR item_name LIKE '%800%')
    ORDER BY 
        CASE grade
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

correct_runs = cursor.fetchall()
if correct_runs:
    print("初中及以上的耐力跑数据：")
    for row in correct_runs:
        print(f"  {row[0]} {row[1]} - {row[2]} ({row[3]})")
else:
    print("⚠️ 未找到初中及以上的耐力跑数据")

# 5. 各年级项目统计
print("\n5. 小学各年级项目数统计：")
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
