#!/usr/bin/env python3
"""
重新导入BMI评分标准（包含超重等级）
"""
import sqlite3
import csv
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 年级映射
grade_columns = {
    '一年级': '小学一年级',
    '二年级': '小学二年级',
    '三年级': '小学三年级',
    '四年级': '小学四年级',
    '五年级': '小学五年级',
    '六年级': '小学六年级',
    '初一': '初中一年级',
    '初二': '初中二年级',
    '初三': '初中三年级',
    '高一': '高中一年级',
    '高二': '高中二年级',
    '高三': '高中三年级',
    '大学': '大学一年级'
}

def import_bmi_standards(csv_file, gender):
    """导入BMI评分标准"""
    print(f'\n导入 {csv_file} ({gender})...')
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # 按年级组织数据
    for grade_short, grade_full in grade_columns.items():
        scoring_table = {}
        
        for row in rows:
            score = row['单项得分']
            value = row[grade_short]
            
            if value and value.strip():
                scoring_table[score] = value.strip()
        
        if scoring_table:
            # 转换为JSON
            scoring_table_json = json.dumps(scoring_table, ensure_ascii=False)
            
            # 更新数据库
            cursor.execute("""
                UPDATE national_standard_items
                SET scoring_table = ?
                WHERE grade = ? AND gender = ? AND item_code = 'bmi'
            """, (scoring_table_json, grade_full, gender))
            
            affected = cursor.rowcount
            if affected > 0:
                print(f'  更新 {grade_full} {gender}: {len(scoring_table)}个等级')
            else:
                print(f'  警告: 未找到记录 {grade_full} {gender}')

# 导入男生BMI标准
import_bmi_standards('国家学生体质健康标准/男生BMI评分标准.csv', '男')

# 导入女生BMI标准
import_bmi_standards('国家学生体质健康标准/女生BMI评分标准.csv', '女')

conn.commit()

# 验证导入结果
print('\n验证导入结果:')
cursor.execute("""
    SELECT grade, gender, scoring_table
    FROM national_standard_items
    WHERE item_code = 'bmi'
    ORDER BY grade, gender
    LIMIT 5
""")

for row in cursor.fetchall():
    grade, gender, scoring_table_json = row
    table = json.loads(scoring_table_json)
    print(f'\n{grade} {gender}:')
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        print(f'  {score}分: {table[str(score)]}')

# 验证李浩宇的BMI
print('\n\n验证李浩宇的BMI评分:')
cursor.execute("""
    SELECT scoring_table
    FROM national_standard_items
    WHERE grade='小学一年级' AND gender='男' AND item_code='bmi'
""")
result = cursor.fetchone()
if result:
    table = json.loads(result[0])
    bmi = 19.5
    
    print(f'李浩宇 BMI={bmi}')
    print('评分表:')
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        criterion = table[str(score)]
        print(f'  {score}分: {criterion}', end='')
        
        # 检查是否匹配
        if '~' in criterion:
            min_val, max_val = map(float, criterion.split('~'))
            if min_val <= bmi <= max_val:
                print(' ✓ 匹配')
            else:
                print()
        elif '≤' in criterion:
            threshold = float(criterion.replace('≤', ''))
            if bmi <= threshold:
                print(' ✓ 匹配')
            else:
                print()
        elif '≥' in criterion:
            threshold = float(criterion.replace('≥', ''))
            if bmi >= threshold:
                print(' ✓ 匹配')
            else:
                print()

conn.close()
print('\n导入完成！')
