#!/usr/bin/env python3
"""
测试BMI评分逻辑
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 获取BMI评分表
cursor.execute('''
    SELECT scoring_table 
    FROM national_standard_items 
    WHERE grade='小学五年级' AND gender='男' AND item_code='bmi'
''')

result = cursor.fetchone()
bmi_table = json.loads(result[0])

print('BMI评分表 (小学五年级男):')
for score in sorted([int(k) for k in bmi_table.keys()], reverse=True):
    print(f'  {score}分: {bmi_table[str(score)]}')

# 测试用例
test_cases = [
    (14.0, '偏瘦，低于正常下限'),
    (14.3, '偏瘦，刚好≤14.3'),
    (14.4, '正常下限'),
    (18.0, '正常范围'),
    (21.4, '正常上限'),
    (22.0, '偏胖，超过正常上限'),
    (24.0, '偏胖，接近≥24.2'),
    (24.2, '偏胖，刚好≥24.2'),
    (25.0, '偏胖，超过≥24.2'),
]

def get_bmi_score(bmi, scoring_table):
    """模拟后端的BMI评分逻辑"""
    sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
    
    normal_range = None
    
    for score in sorted_scores:
        criterion = scoring_table[str(score)]
        
        # 处理范围格式
        if '~' in criterion:
            min_val, max_val = map(float, criterion.split('~'))
            if min_val <= bmi <= max_val:
                return score
            if score == 100:
                normal_range = (min_val, max_val)
        
        # 处理小于等于
        elif '≤' in criterion:
            threshold = float(criterion.replace('≤', ''))
            if bmi <= threshold:
                return score
        
        # 处理大于等于
        elif '≥' in criterion:
            threshold = float(criterion.replace('≥', ''))
            if bmi >= threshold:
                return score
    
    # 处理间隙值
    if normal_range:
        min_normal, max_normal = normal_range
        if bmi > max_normal:
            return 60  # 偏胖
        elif bmi < min_normal:
            return 80  # 偏瘦
    
    return sorted_scores[-1]

print('\n测试BMI评分:')
print('-' * 60)
for bmi, description in test_cases:
    score = get_bmi_score(bmi, bmi_table)
    print(f'BMI {bmi:5.1f} ({description:20s}): {score}分')

# 验证王哈图的BMI
print('\n验证王哈图:')
cursor.execute("""
    SELECT s.real_name, pt.height, pt.weight, pt.total_score
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    WHERE s.real_name = '王哈图'
""")
result = cursor.fetchone()
if result:
    name, height, weight, total_score = result
    bmi = weight / ((height/100)**2)
    bmi_score = get_bmi_score(bmi, bmi_table)
    print(f'{name}: 身高{height}cm, 体重{weight}kg')
    print(f'BMI: {bmi:.1f}')
    print(f'BMI得分: {bmi_score}分')
    print(f'标准分: {total_score}')

conn.close()
