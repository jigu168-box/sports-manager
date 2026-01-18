#!/usr/bin/env python3
"""验证评分标准数据"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 检查小学一年级男生的数据
cursor.execute("""
    SELECT item_name, unit, weight, scoring_criteria 
    FROM national_standard_items 
    WHERE grade='小学一年级' AND gender='男'
    ORDER BY sort_order
""")

print("小学一年级 男生 测试项目:")
print("=" * 80)
for row in cursor.fetchall():
    item_name, unit, weight, criteria_json = row
    criteria = json.loads(criteria_json) if criteria_json else {}
    
    print(f"\n{item_name} ({unit}) - 权重: {weight}%")
    if criteria:
        if 'excellent' in criteria:
            print(f"  优秀: {criteria['excellent'].get('value', '-')}")
        if 'good' in criteria:
            print(f"  良好: {criteria['good'].get('value', '-')}")
        if 'pass' in criteria:
            print(f"  及格: {criteria['pass'].get('value', '-')}")
    else:
        print("  无评分标准")

# 统计有评分标准的项目数
cursor.execute("""
    SELECT COUNT(*) 
    FROM national_standard_items 
    WHERE scoring_criteria IS NOT NULL AND scoring_criteria != ''
""")
count_with_criteria = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM national_standard_items")
total_count = cursor.fetchone()[0]

print("\n" + "=" * 80)
print(f"总项目数: {total_count}")
print(f"有评分标准: {count_with_criteria}")
print(f"覆盖率: {count_with_criteria/total_count*100:.1f}%")

conn.close()
