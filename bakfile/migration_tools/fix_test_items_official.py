#!/usr/bin/env python3
"""
根据官方标准文档修正测试项目
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 清空现有数据
print("清空现有测试项目...")
cursor.execute("DELETE FROM national_standard_items")
conn.commit()

# 获取版本ID
cursor.execute("SELECT id FROM national_standard_versions WHERE version_code = 'V2014'")
version_id = cursor.fetchone()[0]
print(f"使用版本ID: {version_id}\n")

def add_item(grade, gender, item_code, item_name, unit, sort_order, weight):
    """添加测试项目"""
    cursor.execute("""
        INSERT INTO national_standard_items 
        (version_id, item_code, item_name, item_type, grade, gender, unit, weight, is_active, sort_order)
        VALUES (?, ?, ?, 'required', ?, ?, ?, ?, 1, ?)
    """, (version_id, item_code, item_name, grade, gender, unit, weight, sort_order))
    print(f"  ✓ {gender} - {item_name} (权重{weight}%)")

# 小学一年级至大学四年级 - 体重指数(BMI) 15% + 肺活量 15%
# 这两项对所有年级都一样
def add_common_items(grade, gender, start_order=1):
    """添加通用项目：体重指数和肺活量"""
    add_item(grade, gender, 'bmi', '体重指数(BMI)', 'BMI', start_order, 15.0)
    add_item(grade, gender, 'vital_capacity', '肺活量', 'ml', start_order+1, 15.0)
    return start_order + 2

# 小学一、二年级 (5项)
print("添加小学一、二年级:")
for grade in ['小学一年级', '小学二年级']:
    print(f"\n{grade}:")
    for gender in ['男', '女']:
        order = add_common_items(grade, gender, 1)
        add_item(grade, gender, 'run_50m', '50米跑', '秒', order, 20.0)
        add_item(grade, gender, 'sit_and_reach', '坐位体前屈', 'cm', order+1, 30.0)
        add_item(grade, gender, 'skip_rope', '1分钟跳绳', '次', order+2, 20.0)

# 小学三、四年级 (6项)
print("\n\n添加小学三、四年级:")
for grade in ['小学三年级', '小学四年级']:
    print(f"\n{grade}:")
    for gender in ['男', '女']:
        order = add_common_items(grade, gender, 1)
        add_item(grade, gender, 'run_50m', '50米跑', '秒', order, 20.0)
        add_item(grade, gender, 'sit_and_reach', '坐位体前屈', 'cm', order+1, 20.0)
        add_item(grade, gender, 'skip_rope', '1分钟跳绳', '次', order+2, 20.0)
        add_item(grade, gender, 'sit_up', '1分钟仰卧起坐', '次', order+3, 10.0)

# 小学五、六年级 (7项)
print("\n\n添加小学五、六年级:")
for grade in ['小学五年级', '小学六年级']:
    print(f"\n{grade}:")
    for gender in ['男', '女']:
        order = add_common_items(grade, gender, 1)
        add_item(grade, gender, 'run_50m', '50米跑', '秒', order, 20.0)
        add_item(grade, gender, 'sit_and_reach', '坐位体前屈', 'cm', order+1, 10.0)
        add_item(grade, gender, 'skip_rope', '1分钟跳绳', '次', order+2, 10.0)
        add_item(grade, gender, 'sit_up', '1分钟仰卧起坐', '次', order+3, 20.0)
        add_item(grade, gender, 'run_50m_8', '50米×8往返跑', '分秒', order+4, 10.0)

# 初中、高中、大学各年级 (7项)
print("\n\n添加初中、高中、大学各年级:")
all_grades = [
    '初中一年级', '初中二年级', '初中三年级',
    '高中一年级', '高中二年级', '高中三年级',
    '大学一年级', '大学二年级', '大学三年级', '大学四年级'
]

for grade in all_grades:
    print(f"\n{grade}:")
    
    # 男生
    order = add_common_items(grade, '男', 1)
    add_item(grade, '男', 'run_50m', '50米跑', '秒', order, 20.0)
    add_item(grade, '男', 'sit_and_reach', '坐位体前屈', 'cm', order+1, 10.0)
    add_item(grade, '男', 'standing_long_jump', '立定跳远', 'cm', order+2, 10.0)
    add_item(grade, '男', 'pull_up', '引体向上', '次', order+3, 10.0)
    add_item(grade, '男', 'run_1000m', '1000米跑', '分秒', order+4, 20.0)
    
    # 女生
    order = add_common_items(grade, '女', 1)
    add_item(grade, '女', 'run_50m', '50米跑', '秒', order, 20.0)
    add_item(grade, '女', 'sit_and_reach', '坐位体前屈', 'cm', order+1, 10.0)
    add_item(grade, '女', 'standing_long_jump', '立定跳远', 'cm', order+2, 10.0)
    add_item(grade, '女', 'sit_up', '1分钟仰卧起坐', '次', order+3, 10.0)
    add_item(grade, '女', 'run_800m', '800米跑', '分秒', order+4, 20.0)

conn.commit()

# 统计
cursor.execute("SELECT COUNT(*) FROM national_standard_items")
total = cursor.fetchone()[0]
print(f"\n\n{'='*60}")
print(f"总计添加 {total} 个测试项目")
print(f"{'='*60}")

# 按年级统计
cursor.execute("""
    SELECT grade, gender, COUNT(*) 
    FROM national_standard_items 
    GROUP BY grade, gender 
    ORDER BY 
        CASE 
            WHEN grade LIKE '小学%' THEN 1
            WHEN grade LIKE '初中%' THEN 2
            WHEN grade LIKE '高中%' THEN 3
            WHEN grade LIKE '大学%' THEN 4
        END,
        grade, gender
""")

print("\n各年级项目统计:")
print(f"{'年级':<20} {'性别':<5} {'项目数':<5}")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]:<18} {row[1]:<5} {row[2]}项")

conn.close()
print("\n修正完成！")
