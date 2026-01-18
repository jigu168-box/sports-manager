#!/usr/bin/env python3
"""
检查陈一凡的成绩
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 查询陈一凡的信息 ===\n")

# 查询陈一凡的体测记录
cursor.execute("""
    SELECT pt.*, s.real_name, s.gender, c.grade
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE s.real_name = '陈一凡'
    LIMIT 1
""")

row = cursor.fetchone()
if not row:
    print("未找到陈一凡的记录")
    exit(1)

columns = [desc[0] for desc in cursor.description]
data = dict(zip(columns, row))

print(f"学生: {data['real_name']}")
print(f"性别: {data['gender']}")
print(f"年级: {data['grade']}")
print(f"肺活量: {data['vital_capacity']}ml")
print(f"数据库中的肺活量得分: 查看total_score")

# 年级映射
grade_mapping = {
    '一年级': '小学一年级', '二年级': '小学二年级', '三年级': '小学三年级',
    '四年级': '小学四年级', '五年级': '小学五年级', '六年级': '小学六年级',
    '初一': '初中一年级', '初二': '初中二年级', '初三': '初中三年级',
    '高一': '高中一年级', '高二': '高中二年级', '高三': '高中三年级'
}

full_grade = grade_mapping.get(data['grade'], data['grade'])
gender_cn = '男' if data['gender'] == 'male' else '女'

print(f"\n=== 查询评分标准 ===")
print(f"查询条件: {full_grade} {gender_cn}")

# 查询肺活量评分标准
cursor.execute("""
    SELECT item_name, scoring_table
    FROM national_standard_items
    WHERE grade=? AND gender=? AND item_code='vital_capacity'
""", (full_grade, gender_cn))

standard = cursor.fetchone()
if standard:
    item_name, scoring_table_json = standard
    scoring_table = json.loads(scoring_table_json)
    
    print(f"\n项目: {item_name}")
    print(f"评分表:")
    
    # 按分数排序显示
    sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
    for score in sorted_scores:
        threshold = scoring_table[str(score)]
        print(f"  {score}分: {threshold}")
    
    # 计算得分
    value = data['vital_capacity']
    print(f"\n实际成绩: {value}ml")
    
    calculated_score = None
    for score in sorted_scores:
        threshold = float(scoring_table[str(score)])
        if value >= threshold:
            calculated_score = score
            print(f"应该得分: {calculated_score}分 (≥{threshold})")
            break
    
    if calculated_score is None:
        calculated_score = sorted_scores[-1]
        print(f"应该得分: {calculated_score}分 (最低分)")
else:
    print("未找到评分标准！")

conn.close()
