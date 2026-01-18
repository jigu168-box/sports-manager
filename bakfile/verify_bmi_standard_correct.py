#!/usr/bin/env python3
"""
正确验证系统中的BMI评分表是否符合国家标准
（考虑到80分有两个条件需要合并）
"""
import sqlite3
import json
import csv

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 验证BMI评分表符合性 ===\n")

# 读取标准评分表（正确处理多个80分）
def load_standard_table(csv_file):
    """从CSV文件加载标准评分表，合并相同分数的条件"""
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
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
    
    standards = {}
    for grade_short, grade_full in grade_columns.items():
        # 使用字典存储，相同分数的条件用列表收集
        score_dict = {}
        
        for row in rows:
            score = row['单项得分']
            value = row.get(grade_short, '').strip()
            
            if value:
                if score not in score_dict:
                    score_dict[score] = []
                score_dict[score].append(value)
        
        # 合并相同分数的条件（用分号分隔）
        scoring_table = {}
        for score, values in score_dict.items():
            scoring_table[score] = ';'.join(values)
        
        if scoring_table:
            standards[grade_full] = scoring_table
    
    return standards

# 加载男生和女生的标准评分表
print("加载国家标准评分表...")
male_standards = load_standard_table('国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-1男生体重指数（BMI）单项评分表.csv')
female_standards = load_standard_table('国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-2女生体重指数（BMI）单项评分表单位（千克 米2）.csv')

print(f"男生标准: {len(male_standards)} 个年级")
print(f"女生标准: {len(female_standards)} 个年级\n")

# 获取数据库中的评分表
cursor.execute("""
    SELECT grade, gender, scoring_table
    FROM national_standard_items
    WHERE item_code = 'bmi'
    ORDER BY grade, gender
""")

db_tables = {}
for row in cursor.fetchall():
    grade, gender, scoring_table_json = row
    db_tables[(grade, gender)] = json.loads(scoring_table_json)

print(f"数据库中: {len(db_tables)} 个评分表\n")

# 对比验证
print("=" * 80)
print("对比验证结果")
print("=" * 80)

all_match = True
mismatches = []

for grade, gender in sorted(db_tables.keys()):
    gender_cn = '男' if gender == '男' else '女'
    standard = male_standards.get(grade) if gender == '男' else female_standards.get(grade)
    db_table = db_tables[(grade, gender)]
    
    if not standard:
        print(f"⚠️  {grade} {gender_cn}: 标准文件中未找到")
        continue
    
    # 对比
    match = True
    details = []
    
    for score in ['100', '80', '60']:
        std_value = standard.get(score, '')
        db_value = db_table.get(score, '')
        
        if std_value != db_value:
            match = False
            details.append(f"  {score}分: 标准[{std_value}] vs 数据库[{db_value}]")
    
    if match:
        print(f"✓ {grade} {gender_cn}: 完全匹配")
    else:
        print(f"✗ {grade} {gender_cn}: 不匹配")
        for detail in details:
            print(detail)
        all_match = False
        mismatches.append((grade, gender_cn))

print("\n" + "=" * 80)
if all_match:
    print("✓ 所有评分表完全符合国家标准！")
else:
    print(f"✗ 发现 {len(mismatches)} 个不匹配的评分表")
    print("不匹配列表:")
    for grade, gender in mismatches:
        print(f"  - {grade} {gender}")

# 详细对比示例
print("\n" + "=" * 80)
print("详细对比示例：小学五年级男生")
print("=" * 80)

grade = '小学五年级'
gender = '男'

if grade in male_standards and (grade, gender) in db_tables:
    std = male_standards[grade]
    db = db_tables[(grade, gender)]
    
    print("\n国家标准（合并后）:")
    for score in sorted([int(k) for k in std.keys()], reverse=True):
        print(f"  {score}分: {std[str(score)]}")
    
    print("\n数据库中:")
    for score in sorted([int(k) for k in db.keys()], reverse=True):
        print(f"  {score}分: {db[str(score)]}")
    
    print("\n对比:")
    for score in ['100', '80', '60']:
        std_val = std.get(score, '')
        db_val = db.get(score, '')
        match = "✓" if std_val == db_val else "✗"
        print(f"  {score}分: {match} {'' if std_val == db_val else f'(标准: {std_val}, 数据库: {db_val})'}")

# 测试案例
print("\n" + "=" * 80)
print("测试案例验证")
print("=" * 80)

test_cases = [
    ('李浩宇', '小学一年级', '男', 19.5, 80),
    ('王哈图', '小学五年级', '男', 24.0, 80)
]

for name, grade, gender, bmi, expected_score in test_cases:
    print(f"\n{name} ({grade} {gender}, BMI={bmi}):")
    
    if (grade, gender) in db_tables:
        table = db_tables[(grade, gender)]
        
        # 查找得分
        actual_score = None
        matched_condition = None
        
        for score in sorted([int(k) for k in table.keys()], reverse=True):
            criterion = table[str(score)]
            conditions = criterion.split(';')
            
            for cond in conditions:
                cond = cond.strip()
                
                if '~' in cond:
                    min_val, max_val = map(float, cond.split('~'))
                    if min_val <= bmi <= max_val:
                        actual_score = score
                        matched_condition = cond
                        break
                elif '≤' in cond:
                    threshold = float(cond.replace('≤', ''))
                    if bmi <= threshold:
                        actual_score = score
                        matched_condition = cond
                        break
                elif '≥' in cond:
                    threshold = float(cond.replace('≥', ''))
                    if bmi >= threshold:
                        actual_score = score
                        matched_condition = cond
                        break
            
            if actual_score:
                break
        
        if actual_score == expected_score:
            print(f"  ✓ 得分: {actual_score}分 (匹配条件: {matched_condition})")
        else:
            print(f"  ✗ 得分: {actual_score}分 (期望: {expected_score}分)")

conn.close()
