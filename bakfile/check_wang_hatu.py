import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查找王哈图的信息
cursor.execute("""
    SELECT s.id, s.real_name, s.gender, c.grade, c.class_name,
           pt.height, pt.weight, pt.vital_capacity, pt.run_50m, pt.sit_and_reach, pt.skip_rope,
           pt.total_score, pt.bonus_score, pt.composite_score
    FROM students s
    JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
    JOIN classes c ON scr.class_id = c.id
    LEFT JOIN physical_tests pt ON s.id = pt.student_id
    WHERE s.real_name = '王哈图'
""")

result = cursor.fetchone()
if not result:
    print('未找到王哈图')
    exit()

student_id, name, gender, grade, class_name, height, weight, vital_capacity, run_50m, sit_and_reach, skip_rope, \
total_score, bonus_score, composite_score = result

print(f'=== 学生信息 ===')
print(f'姓名: {name}')
print(f'性别: {gender}')
print(f'年级: {grade}')
print(f'班级: {class_name}')
print()

print(f'=== 体测成绩 ===')
print(f'身高: {height} cm')
print(f'体重: {weight} kg')
print(f'肺活量: {vital_capacity} ml')
print(f'50米跑: {run_50m} 秒')
print(f'坐位体前屈: {sit_and_reach} cm')
print(f'一分钟跳绳: {skip_rope} 次')
print()

# 计算BMI
if height and weight:
    bmi = round(weight / ((height / 100) ** 2), 1)
    print(f'BMI: {bmi} kg/m²')
print()

# 获取评分标准
grade_mapping = {
    '一年级': '小学一年级', '二年级': '小学二年级', '三年级': '小学三年级',
    '四年级': '小学四年级', '五年级': '小学五年级', '六年级': '小学六年级'
}
full_grade = grade_mapping.get(grade, grade)
gender_cn = '男' if gender == 'male' else '女'

cursor.execute("""
    SELECT item_code, item_name, scoring_criteria 
    FROM national_standard_items 
    WHERE grade = ? AND gender = ?
""", (full_grade, gender_cn))

standards = {}
for row in cursor.fetchall():
    item_code, item_name, criteria_json = row
    if criteria_json:
        try:
            criteria = json.loads(criteria_json)
            standards[item_code] = {
                'name': item_name,
                'criteria': criteria
            }
        except:
            pass

print(f'=== 评分标准 ({full_grade} {gender_cn}) ===')

def extract_value(obj):
    if obj is None:
        return None
    if isinstance(obj, (int, float)):
        return float(obj)
    if isinstance(obj, str):
        if '~' in obj:
            parts = obj.split('~')
            return (float(parts[0]) + float(parts[1])) / 2
        import re
        match = re.search(r'[\d.]+', obj)
        if match:
            return float(match.group())
    if isinstance(obj, dict):
        for key in ['value', 'min_count', 'max_time', 'min_distance']:
            if key in obj:
                return extract_value(obj[key])
    return None

def calculate_score(value, excellent, good, pass_val, is_reverse=False):
    if value is None or excellent is None or good is None or pass_val is None:
        return None
    
    if is_reverse:
        if value <= excellent:
            return 100
        if value <= good:
            return 85 + (excellent - value) / (excellent - good) * 15
        if value <= pass_val:
            return 60 + (good - value) / (good - pass_val) * 25
        return max(0, 60 - (value - pass_val) / pass_val * 20)
    else:
        if value >= excellent:
            return 100
        if value >= good:
            return 85 + (value - good) / (excellent - good) * 15
        if value >= pass_val:
            return 60 + (value - pass_val) / (good - pass_val) * 25
        return max(0, 60 - (pass_val - value) / pass_val * 20)

# 计算各项得分
scores = []
item_scores = {}

# BMI
if height and weight and 'bmi' in standards:
    bmi_val = weight / ((height / 100) ** 2)
    std = standards['bmi']
    excellent = extract_value(std['criteria'].get('excellent'))
    good = extract_value(std['criteria'].get('good'))
    pass_val = extract_value(std['criteria'].get('pass'))
    
    print(f"\nBMI标准: 优秀={excellent}, 良好={good}, 及格={pass_val}")
    print(f"BMI实际值: {bmi_val:.1f}")
    
    score = calculate_score(bmi_val, excellent, good, pass_val, False)
    if score:
        scores.append(score)
        item_scores['bmi'] = score
        print(f"BMI得分: {score:.1f}")

# 肺活量
if vital_capacity and 'vital_capacity' in standards:
    std = standards['vital_capacity']
    excellent = extract_value(std['criteria'].get('excellent'))
    good = extract_value(std['criteria'].get('good'))
    pass_val = extract_value(std['criteria'].get('pass'))
    
    print(f"\n肺活量标准: 优秀={excellent}, 良好={good}, 及格={pass_val}")
    print(f"肺活量实际值: {vital_capacity}")
    
    score = calculate_score(vital_capacity, excellent, good, pass_val, False)
    if score:
        scores.append(score)
        item_scores['vital_capacity'] = score
        print(f"肺活量得分: {score:.1f}")

# 50米跑
if run_50m and 'run_50m' in standards:
    std = standards['run_50m']
    excellent = extract_value(std['criteria'].get('excellent'))
    good = extract_value(std['criteria'].get('good'))
    pass_val = extract_value(std['criteria'].get('pass'))
    
    print(f"\n50米跑标准: 优秀={excellent}, 良好={good}, 及格={pass_val}")
    print(f"50米跑实际值: {run_50m}")
    
    score = calculate_score(run_50m, excellent, good, pass_val, True)
    if score:
        scores.append(score)
        item_scores['run_50m'] = score
        print(f"50米跑得分: {score:.1f}")

# 坐位体前屈
if sit_and_reach and 'sit_and_reach' in standards:
    std = standards['sit_and_reach']
    excellent = extract_value(std['criteria'].get('excellent'))
    good = extract_value(std['criteria'].get('good'))
    pass_val = extract_value(std['criteria'].get('pass'))
    
    print(f"\n坐位体前屈标准: 优秀={excellent}, 良好={good}, 及格={pass_val}")
    print(f"坐位体前屈实际值: {sit_and_reach}")
    
    score = calculate_score(sit_and_reach, excellent, good, pass_val, False)
    if score:
        scores.append(score)
        item_scores['sit_and_reach'] = score
        print(f"坐位体前屈得分: {score:.1f}")

# 跳绳
if skip_rope and 'skip_rope' in standards:
    std = standards['skip_rope']
    excellent = extract_value(std['criteria'].get('excellent'))
    good = extract_value(std['criteria'].get('good'))
    pass_val = extract_value(std['criteria'].get('pass'))
    
    print(f"\n跳绳标准: 优秀={excellent}, 良好={good}, 及格={pass_val}")
    print(f"跳绳实际值: {skip_rope}")
    
    score = calculate_score(skip_rope, excellent, good, pass_val, False)
    if score:
        scores.append(score)
        item_scores['skip_rope'] = score
        print(f"跳绳得分: {score:.1f}")
        
        # 计算加分
        if score >= 100 and skip_rope > excellent:
            extra = skip_rope - excellent
            bonus_table = {40: 20, 38: 19, 36: 18, 34: 17, 32: 16, 30: 15, 28: 14, 26: 13, 24: 12, 22: 11,
                          20: 10, 18: 9, 16: 8, 14: 7, 12: 6, 10: 5, 8: 4, 6: 3, 4: 2, 2: 1}
            bonus = 0
            for threshold, b in sorted(bonus_table.items(), reverse=True):
                if extra >= threshold:
                    bonus = b
                    break
            print(f"跳绳额外次数: {extra}, 加分: {bonus}")

# 计算标准分
if scores:
    standard_score = sum(scores) / len(scores)
    print(f"\n=== 计算结果 ===")
    print(f"各项得分: {[f'{s:.1f}' for s in scores]}")
    print(f"标准分: {standard_score:.1f}")
    print(f"加分: {bonus_score}")
    print(f"综合分: {composite_score}")
    print(f"\n数据库存储: 标准分={total_score}, 加分={bonus_score}, 综合分={composite_score}")

conn.close()
