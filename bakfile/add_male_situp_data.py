"""
添加小学男生的仰卧起坐数据
根据国家标准表1-13：男生一分钟仰卧起坐、引体向上单项评分表
"""

import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("添加小学男生仰卧起坐数据")
print("=" * 80)

# 获取版本ID
cursor.execute("SELECT id FROM national_standard_versions WHERE is_default = 1")
version_result = cursor.fetchone()
if not version_result:
    print("❌ 未找到默认版本")
    conn.close()
    exit(1)

version_id = version_result[0]
print(f"使用版本ID: {version_id}")

# 男生仰卧起坐评分标准（从CSV文件中提取）
male_situp_standards = {
    '小学三年级': {
        '100': '48',
        '95': '45',
        '90': '42',
        '85': '39',
        '80': '36',
        '78': '34',
        '76': '32',
        '74': '30',
        '72': '28',
        '70': '26',
        '68': '24',
        '66': '22',
        '64': '20',
        '62': '18',
        '60': '16',
        '50': '14',
        '40': '12',
        '30': '10',
        '20': '8',
        '10': '6'
    },
    '小学四年级': {
        '100': '49',
        '95': '46',
        '90': '43',
        '85': '40',
        '80': '37',
        '78': '35',
        '76': '33',
        '74': '31',
        '72': '29',
        '70': '27',
        '68': '25',
        '66': '23',
        '64': '21',
        '62': '19',
        '60': '17',
        '50': '15',
        '40': '13',
        '30': '11',
        '20': '9',
        '10': '7'
    },
    '小学五年级': {
        '100': '50',
        '95': '47',
        '90': '44',
        '85': '41',
        '80': '38',
        '78': '36',
        '76': '34',
        '74': '32',
        '72': '30',
        '70': '28',
        '68': '26',
        '66': '24',
        '64': '22',
        '62': '20',
        '60': '18',
        '50': '16',
        '40': '14',
        '30': '12',
        '20': '10',
        '10': '8'
    },
    '小学六年级': {
        '100': '51',
        '95': '48',
        '90': '45',
        '85': '42',
        '80': '39',
        '78': '37',
        '76': '35',
        '74': '33',
        '72': '31',
        '70': '29',
        '68': '27',
        '66': '25',
        '64': '23',
        '62': '21',
        '60': '19',
        '50': '17',
        '40': '15',
        '30': '13',
        '20': '11',
        '10': '9'
    }
}

# 添加数据
print("\n添加数据：")
print("-" * 80)

for grade, scoring_table in male_situp_standards.items():
    # 检查是否已存在
    cursor.execute("""
        SELECT id FROM national_standard_items
        WHERE grade = ? AND gender = '男' AND item_code = 'sit_up'
    """, (grade,))
    
    existing = cursor.fetchone()
    
    if existing:
        print(f"⚠️ {grade} 男生仰卧起坐数据已存在 (ID: {existing[0]})，跳过")
        continue
    
    # 插入新数据
    cursor.execute("""
        INSERT INTO national_standard_items 
        (version_id, item_code, item_name, grade, gender, scoring_table, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
    """, (
        version_id,
        'sit_up',
        '一分钟仰卧起坐',
        grade,
        '男',
        json.dumps(scoring_table, ensure_ascii=False)
    ))
    
    print(f"✅ 已添加: {grade} 男生 - 一分钟仰卧起坐")

conn.commit()

# 验证结果
print("\n验证结果：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade LIKE '小学%'
    AND gender = '男'
    AND (item_code = 'sit_up' OR item_name LIKE '%仰卧起坐%')
    ORDER BY 
        CASE grade
            WHEN '小学三年级' THEN 3
            WHEN '小学四年级' THEN 4
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
        END
""")

results = cursor.fetchall()
if results:
    print("小学男生仰卧起坐数据：")
    for row in results:
        print(f"  {row[0]} {row[1]} - {row[2]} ({row[3]})")
else:
    print("⚠️ 未找到数据")

# 统计各年级项目数
print("\n各年级项目数统计：")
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
print("完成")
print("=" * 80)
