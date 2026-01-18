#!/usr/bin/env python3
"""
详细检查王哈图的成绩计算
"""
import sqlite3
import json
from item_weights_config import get_item_weights

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查询王哈图
cursor.execute("""
    SELECT pt.*, s.real_name, c.grade
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE s.real_name = '王哈图'
""")

row = cursor.fetchone()
columns = [desc[0] for desc in cursor.description]
data = dict(zip(columns, row))

print("=== 王哈图详细成绩 ===\n")
print(f"数据库中的标准分: {data['total_score']}")
print(f"数据库中的加分: {data['bonus_score']}")
print(f"数据库中的综合分: {data['composite_score']}")

# 获取评分标准
cursor.execute("""
    SELECT item_code, scoring_table
    FROM national_standard_items
    WHERE grade='小学五年级' AND gender='男'
""")

standards = {}
for row in cursor.fetchall():
    item_code, scoring_table_json = row
    standards[item_code] = json.loads(scoring_table_json)

# 计算各项得分
def get_score(value, scoring_table, is_reverse=False):
    """处理阶梯式评分，包括BMI的范围格式和分号分隔的多个条件"""
    if value is None or not scoring_table:
        return None
    
    sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
    
    # 检查是否是BMI类型的范围格式
    first_value = scoring_table[str(sorted_scores[0])]
    is_range_format = '~' in first_value or '≤' in first_value or '≥' in first_value or ';' in first_value
    
    if is_range_format:
        # BMI类型：处理范围和比较符号
        for score in sorted_scores:
            criterion = scoring_table[str(score)]
            
            # 处理多个条件（用分号分隔）
            conditions = criterion.split(';')
            
            for cond in conditions:
                cond = cond.strip()
                
                # 处理范围格式 "14.4~21.4"
                if '~' in cond:
                    try:
                        min_val, max_val = map(float, cond.split('~'))
                        if min_val <= value <= max_val:
                            return score
                    except:
                        continue
                
                # 处理小于等于 "≤14.3"
                elif '≤' in cond:
                    try:
                        threshold = float(cond.replace('≤', ''))
                        if value <= threshold:
                            return score
                    except:
                        continue
                
                # 处理大于等于 "≥24.2"
                elif '≥' in cond:
                    try:
                        threshold = float(cond.replace('≥', ''))
                        if value >= threshold:
                            return score
                    except:
                        continue
        
        # 如果没有匹配，返回最低分
        return sorted_scores[-1]
    else:
        # 普通数值格式
        if is_reverse:
            for score in sorted_scores:
                if value <= float(scoring_table[str(score)]):
                    return score
        else:
            for score in sorted_scores:
                if value >= float(scoring_table[str(score)]):
                    return score
        return sorted_scores[-1]

print(f"\n=== 重新计算各项得分 ===\n")

scores = {}

# BMI
bmi = data['weight'] / ((data['height']/100)**2)
bmi = round(bmi, 1)  # 保留一位小数
print(f"BMI计算: {data['weight']} / ({data['height']}/100)² = {bmi:.1f}")

if 'bmi' in standards:
    bmi_score = get_score(bmi, standards['bmi'])
    scores['bmi'] = bmi_score
    print(f"BMI {bmi:.1f}: {bmi_score}分")

# 其他项目
if data['vital_capacity']:
    scores['vital_capacity'] = get_score(data['vital_capacity'], standards['vital_capacity'])
    print(f"肺活量 {data['vital_capacity']}ml: {scores['vital_capacity']}分")

if data['run_50m']:
    scores['run_50m'] = get_score(data['run_50m'], standards['run_50m'], True)
    print(f"50米跑 {data['run_50m']}秒: {scores['run_50m']}分")

if data['sit_and_reach']:
    scores['sit_and_reach'] = get_score(data['sit_and_reach'], standards['sit_and_reach'])
    print(f"坐位体前屈 {data['sit_and_reach']}cm: {scores['sit_and_reach']}分")

if data['skip_rope']:
    scores['skip_rope'] = get_score(data['skip_rope'], standards['skip_rope'])
    print(f"跳绳 {data['skip_rope']}次: {scores['skip_rope']}分")

# 使用权重计算
weights = get_item_weights('五年级', 'male')

print(f"\n=== 加权计算 ===\n")
weighted_sum = 0
total_weight = 0

for item, score in scores.items():
    weight = weights.get(item, 0)
    if weight > 0:
        contribution = score * weight
        weighted_sum += contribution
        total_weight += weight
        print(f"{item}: {score} × {weight} = {contribution:.2f}")

print(f"\n加权和: {weighted_sum:.2f}")
print(f"权重总和: {total_weight:.2f}")
standard_score = weighted_sum / total_weight if total_weight > 0 else 0
print(f"标准分: {weighted_sum:.2f} / {total_weight:.2f} = {standard_score:.1f}")

print(f"\n数据库标准分: {data['total_score']}")
print(f"计算标准分: {standard_score:.1f}")
print(f"差异: {abs(data['total_score'] - standard_score):.1f}")

conn.close()
