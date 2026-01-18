#!/usr/bin/env python3
"""
验证权重计算结果
"""
import sqlite3
import json
from item_weights_config import get_item_weights

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 验证王哈图的成绩（五年级男生）===\n")

# 查询王哈图的体测记录
cursor.execute("""
    SELECT pt.*, s.real_name, c.grade
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE s.real_name = '王哈图'
    LIMIT 1
""")

row = cursor.fetchone()
if not row:
    print("未找到王哈图的记录")
    exit(1)

columns = [desc[0] for desc in cursor.description]
data = dict(zip(columns, row))

print(f"学生: {data['real_name']}")
print(f"年级: {data['grade']}")
print(f"\n体测成绩:")
print(f"  身高: {data['height']}cm")
print(f"  体重: {data['weight']}kg")
print(f"  BMI: {data['weight'] / ((data['height']/100)**2):.1f}")
print(f"  肺活量: {data['vital_capacity']}ml")
print(f"  50米跑: {data['run_50m']}秒")
print(f"  坐位体前屈: {data['sit_and_reach']}cm")
print(f"  跳绳: {data['skip_rope']}次")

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
    sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
    if is_reverse:
        for score in sorted_scores:
            if value <= float(scoring_table[str(score)]):
                return score
    else:
        for score in sorted_scores:
            if value >= float(scoring_table[str(score)]):
                return score
    return sorted_scores[-1]

scores = {}

# BMI
bmi = data['weight'] / ((data['height']/100)**2)
if 'bmi' in standards:
    # BMI是范围值，需要特殊处理
    bmi_table = standards['bmi']
    sorted_scores = sorted([int(k) for k in bmi_table.keys()], reverse=True)
    bmi_score = 70  # 默认
    for score in sorted_scores:
        threshold = bmi_table[str(score)]
        if '~' in threshold:
            min_val, max_val = map(float, threshold.split('~'))
            if min_val <= bmi <= max_val:
                bmi_score = score
                break
    scores['bmi'] = bmi_score

# 肺活量
if data['vital_capacity'] and 'vital_capacity' in standards:
    scores['vital_capacity'] = get_score(data['vital_capacity'], standards['vital_capacity'])

# 50米跑
if data['run_50m'] and 'run_50m' in standards:
    scores['run_50m'] = get_score(data['run_50m'], standards['run_50m'], True)

# 坐位体前屈
if data['sit_and_reach'] and 'sit_and_reach' in standards:
    scores['sit_and_reach'] = get_score(data['sit_and_reach'], standards['sit_and_reach'])

# 跳绳
if data['skip_rope'] and 'skip_rope' in standards:
    scores['skip_rope'] = get_score(data['skip_rope'], standards['skip_rope'])

print(f"\n各项得分:")
for item, score in scores.items():
    print(f"  {item}: {score}分")

# 获取权重
weights = get_item_weights('五年级', 'male')

print(f"\n权重配置:")
for item, weight in weights.items():
    print(f"  {item}: {weight*100}%")

# 计算标准分
print(f"\n计算过程:")
weighted_sum = 0
total_weight = 0
for item, score in scores.items():
    weight = weights.get(item, 0)
    contribution = score * weight
    weighted_sum += contribution
    total_weight += weight
    print(f"  {item}: {score} × {weight*100}% = {contribution:.1f}")

print(f"\n加权和: {weighted_sum:.1f}")
print(f"权重总和: {total_weight:.1f}")

# 归一化（处理缺测项目）
if total_weight > 0:
    standard_score = weighted_sum / total_weight
else:
    standard_score = 0

print(f"标准分 = {weighted_sum:.1f} / {total_weight:.1f} = {standard_score:.1f}")

# 对比数据库中的值
print(f"\n数据库中的标准分: {data['total_score']}")
print(f"计算的标准分: {standard_score:.1f}")
print(f"差异: {abs(data['total_score'] - standard_score):.1f}")

if abs(data['total_score'] - standard_score) < 0.5:
    print("\n✅ 计算正确！")
else:
    print("\n⚠️  存在差异")

conn.close()
