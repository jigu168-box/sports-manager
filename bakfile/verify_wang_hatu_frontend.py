#!/usr/bin/env python3
"""
验证前端评分计算 - 王哈图的成绩
对比后端数据库中的成绩和前端应该计算出的成绩
"""
import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 验证王哈图的成绩计算 ===\n")

# 查询王哈图的体测记录
cursor.execute("""
    SELECT pt.*, s.real_name, s.gender
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    WHERE s.real_name = '王哈图'
    LIMIT 1
""")

row = cursor.fetchone()
if not row:
    print("未找到王哈图的记录")
    exit(1)

# 解析数据
columns = [desc[0] for desc in cursor.description]
data = dict(zip(columns, row))

print(f"学生: {data['real_name']}")
print(f"性别: {data['gender']}")
print(f"年级: {data['grade']}")
print(f"\n=== 体测成绩 ===")
print(f"身高: {data['height']}cm")
print(f"体重: {data['weight']}kg")

# 计算BMI
bmi = data['weight'] / ((data['height'] / 100) ** 2)
bmi = round(bmi, 1)
print(f"BMI: {bmi}")

print(f"肺活量: {data['vital_capacity']}ml")
print(f"50米跑: {data['run_50m']}秒")
print(f"坐位体前屈: {data['sit_and_reach']}cm")
print(f"跳绳: {data['skip_rope']}次")

print(f"\n=== 数据库中的得分 ===")
print(f"标准分: {data['total_score']}")
print(f"加分: {data['bonus_score']}")
print(f"综合分: {data['composite_score']}")

# 获取评分标准
print(f"\n=== 评分标准（五年级男生）===")

items = ['vital_capacity', 'run_50m', 'sit_and_reach', 'skip_rope']
item_names = {
    'vital_capacity': '肺活量',
    'run_50m': '50米跑',
    'sit_and_reach': '坐位体前屈',
    'skip_rope': '跳绳'
}

expected_scores = {}

for item_code in items:
    cursor.execute("""
        SELECT item_name, scoring_table
        FROM national_standard_items
        WHERE grade='小学五年级' AND gender='男' AND item_code=?
    """, (item_code,))
    
    standard = cursor.fetchone()
    if standard:
        item_name, scoring_table_json = standard
        scoring_table = json.loads(scoring_table_json)
        
        # 获取实际成绩
        value = data[item_code]
        
        # 计算得分（阶梯式）
        sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
        
        score = None
        if item_code == 'run_50m':
            # 反向评分
            for s in sorted_scores:
                threshold = float(scoring_table[str(s)])
                if value <= threshold:
                    score = s
                    break
        else:
            # 正向评分
            for s in sorted_scores:
                threshold = float(scoring_table[str(s)])
                if value >= threshold:
                    score = s
                    break
        
        if score is None:
            score = sorted_scores[-1]
        
        expected_scores[item_code] = score
        
        print(f"\n{item_name}:")
        print(f"  实际成绩: {value}")
        print(f"  计算得分: {score}分")
        
        # 显示相关档位
        print(f"  相关档位:")
        for s in sorted_scores[:5]:
            threshold = float(scoring_table[str(s)])
            print(f"    {s}分: {threshold}")

# BMI评分
print(f"\nBMI:")
cursor.execute("""
    SELECT scoring_table
    FROM national_standard_items
    WHERE grade='小学五年级' AND gender='男' AND item_code='bmi'
""")
bmi_standard = cursor.fetchone()
if bmi_standard:
    bmi_table = json.loads(bmi_standard[0])
    sorted_scores = sorted([int(k) for k in bmi_table.keys()], reverse=True)
    
    bmi_score = None
    for s in sorted_scores:
        # BMI是范围值，需要特殊处理
        threshold = bmi_table[str(s)]
        if '~' in threshold:
            min_val, max_val = map(float, threshold.split('~'))
            if min_val <= bmi <= max_val:
                bmi_score = s
                break
    
    if bmi_score is None:
        bmi_score = 70  # 默认分数
    
    expected_scores['bmi'] = bmi_score
    print(f"  实际值: {bmi}")
    print(f"  计算得分: {bmi_score}分")

# 计算标准分
print(f"\n=== 前端应该计算的得分 ===")
total = sum(expected_scores.values())
count = len(expected_scores)
standard_score = round(total / count, 1)

print(f"各项得分: {expected_scores}")
print(f"标准分: {standard_score} (平均分)")
print(f"加分: 0 (没有项目达到100分)")
print(f"综合分: {standard_score}")

print(f"\n=== 对比结果 ===")
print(f"数据库标准分: {data['total_score']}")
print(f"前端计算标准分: {standard_score}")
print(f"差异: {abs(data['total_score'] - standard_score)}")

if abs(data['total_score'] - standard_score) < 0.1:
    print("\n✓ 前端计算逻辑正确！")
else:
    print("\n✗ 前端计算逻辑可能有问题，请检查。")

conn.close()
