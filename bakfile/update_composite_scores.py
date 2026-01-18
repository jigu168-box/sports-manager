"""
更新所有体测记录的综合分
使用与前端相同的评分逻辑
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 获取评分标准
def get_scoring_standards(grade, gender):
    """从数据库获取评分标准"""
    # 转换年级格式
    grade_mapping = {
        '一年级': '小学一年级', '二年级': '小学二年级', '三年级': '小学三年级',
        '四年级': '小学四年级', '五年级': '小学五年级', '六年级': '小学六年级',
        '初一': '初中一年级', '初二': '初中二年级', '初三': '初中三年级',
        '高一': '高中一年级', '高二': '高中二年级', '高三': '高中三年级'
    }
    full_grade = grade_mapping.get(grade, grade)
    gender_cn = '男' if gender == 'male' else '女'
    
    cursor.execute('''
        SELECT item_code, scoring_criteria 
        FROM national_standard_items 
        WHERE grade = ? AND gender = ?
    ''', (full_grade, gender_cn))
    
    standards = {}
    for row in cursor.fetchall():
        item_code, criteria_json = row
        if criteria_json:
            try:
                criteria = json.loads(criteria_json)
                standards[item_code] = {'scoringCriteria': criteria}
            except:
                pass
    return standards

def extract_value(obj):
    """从评分标准对象中提取数值"""
    if obj is None:
        return None
    if isinstance(obj, (int, float)):
        return float(obj)
    if isinstance(obj, str):
        # 处理范围值
        if '~' in obj:
            parts = obj.split('~')
            return (float(parts[0]) + float(parts[1])) / 2
        # 处理比较符号
        import re
        match = re.search(r'[\d.]+', obj)
        if match:
            return float(match.group())
        return None
    if isinstance(obj, dict):
        for key in ['value', 'min_count', 'max_time', 'min_distance']:
            if key in obj:
                return extract_value(obj[key])
    return None

def calculate_score(value, excellent, good, pass_val, is_reverse=False):
    """计算单项得分"""
    if value is None or excellent is None or good is None or pass_val is None:
        return None
    
    if is_reverse:
        # 反向评分（跑步）
        if value <= excellent:
            return 100
        if value <= good:
            return 85 + (excellent - value) / (excellent - good) * 15
        if value <= pass_val:
            return 60 + (good - value) / (good - pass_val) * 25
        return max(0, 60 - (value - pass_val) / pass_val * 20)
    else:
        # 正向评分
        if value >= excellent:
            return 100
        if value >= good:
            return 85 + (value - good) / (excellent - good) * 15
        if value >= pass_val:
            return 60 + (value - pass_val) / (good - pass_val) * 25
        return max(0, 60 - (pass_val - value) / pass_val * 20)

def calculate_item_score(item_code, value, standards):
    """计算单项得分"""
    if value is None:
        return None
    
    standard = standards.get(item_code)
    if not standard or 'scoringCriteria' not in standard:
        return 70  # 默认分数
    
    criteria = standard['scoringCriteria']
    excellent = extract_value(criteria.get('excellent'))
    good = extract_value(criteria.get('good'))
    pass_val = extract_value(criteria.get('pass'))
    
    if excellent is None or good is None or pass_val is None:
        return 70
    
    is_reverse = item_code in ['run_50m', 'run_800m', 'run_1000m', 'run_50m_8x']
    return calculate_score(value, excellent, good, pass_val, is_reverse)

def calculate_bonus(skip_rope, grade, gender, item_score, standards):
    """计算跳绳加分（小学）"""
    if not skip_rope or item_score is None or item_score < 100:
        return 0
    
    # 获取满分标准
    standard = standards.get('skip_rope')
    if not standard or 'scoringCriteria' not in standard:
        return 0
    
    excellent = extract_value(standard['scoringCriteria'].get('excellent'))
    if not excellent or skip_rope <= excellent:
        return 0
    
    extra = skip_rope - excellent
    
    # 加分表
    bonus_table = {40: 20, 38: 19, 36: 18, 34: 17, 32: 16, 30: 15, 28: 14, 26: 13, 24: 12, 22: 11,
                   20: 10, 18: 9, 16: 8, 14: 7, 12: 6, 10: 5, 8: 4, 6: 3, 4: 2, 2: 1}
    
    for threshold, bonus in sorted(bonus_table.items(), reverse=True):
        if extra >= threshold:
            return bonus
    return 0

# 获取所有体测记录
cursor.execute('''
    SELECT pt.id, pt.student_id, s.gender, c.grade,
           pt.height, pt.weight, pt.vital_capacity, pt.run_50m, pt.run_800m, pt.run_1000m,
           pt.sit_and_reach, pt.standing_long_jump, pt.pull_up, pt.skip_rope, pt.sit_up, pt.run_50m_8x
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE pt.test_date IS NOT NULL
''')

records = cursor.fetchall()
print(f'找到 {len(records)} 条体测记录')

# 缓存评分标准
standards_cache = {}

updated = 0
for record in records:
    test_id, student_id, gender, grade, height, weight, vital_capacity, run_50m, run_800m, run_1000m, \
    sit_and_reach, standing_long_jump, pull_up, skip_rope, sit_up, run_50m_8x = record
    
    # 获取评分标准
    cache_key = f'{grade}_{gender}'
    if cache_key not in standards_cache:
        standards_cache[cache_key] = get_scoring_standards(grade, gender)
    standards = standards_cache[cache_key]
    
    # 计算各项得分
    scores = []
    
    # BMI
    if height and weight:
        bmi = weight / ((height / 100) ** 2)
        bmi = round(bmi, 1)  # 保留一位小数，与前端一致
        bmi_score = calculate_item_score('bmi', bmi, standards)
        if bmi_score:
            scores.append(bmi_score)
    
    # 肺活量
    if vital_capacity:
        vc_score = calculate_item_score('vital_capacity', vital_capacity, standards)
        if vc_score:
            scores.append(vc_score)
    
    # 50米跑
    if run_50m:
        run50_score = calculate_item_score('run_50m', run_50m, standards)
        if run50_score:
            scores.append(run50_score)
    
    # 坐位体前屈
    if sit_and_reach:
        sar_score = calculate_item_score('sit_and_reach', sit_and_reach, standards)
        if sar_score:
            scores.append(sar_score)
    
    # 跳绳
    skip_rope_score = None
    if skip_rope:
        skip_rope_score = calculate_item_score('skip_rope', skip_rope, standards)
        if skip_rope_score:
            scores.append(skip_rope_score)
    
    # 仰卧起坐
    if sit_up:
        situp_score = calculate_item_score('sit_up', sit_up, standards)
        if situp_score:
            scores.append(situp_score)
    
    # 立定跳远
    if standing_long_jump:
        slj_score = calculate_item_score('standing_long_jump', standing_long_jump, standards)
        if slj_score:
            scores.append(slj_score)
    
    # 800米/1000米
    if run_800m:
        run800_score = calculate_item_score('run_800m', run_800m, standards)
        if run800_score:
            scores.append(run800_score)
    if run_1000m:
        run1000_score = calculate_item_score('run_1000m', run_1000m, standards)
        if run1000_score:
            scores.append(run1000_score)
    
    # 引体向上
    if pull_up:
        pullup_score = calculate_item_score('pull_up', pull_up, standards)
        if pullup_score:
            scores.append(pullup_score)
    
    # 50米x8
    if run_50m_8x:
        run8x_score = calculate_item_score('run_50m_8x', run_50m_8x, standards)
        if run8x_score:
            scores.append(run8x_score)
    
    # 计算标准分
    standard_score = sum(scores) / len(scores) if scores else 0
    
    # 计算加分（小学跳绳）
    bonus = 0
    primary_grades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
    if grade in primary_grades and skip_rope_score:
        bonus = calculate_bonus(skip_rope, grade, gender, skip_rope_score, standards)
    
    # 综合分
    composite = round(standard_score + bonus, 1)
    
    # 更新数据库
    cursor.execute('''
        UPDATE physical_tests 
        SET total_score = ?, bonus_score = ?, composite_score = ?
        WHERE id = ?
    ''', (round(standard_score, 1), bonus, composite, test_id))
    updated += 1

conn.commit()
print(f'更新了 {updated} 条记录')

# 验证
cursor.execute("""
    SELECT s.real_name, pt.total_score, pt.bonus_score, pt.composite_score 
    FROM physical_tests pt 
    JOIN students s ON pt.student_id = s.id 
    WHERE s.real_name IN ('井嘉雨', '谢蕙宁', '胡依珊')
""")
for row in cursor.fetchall():
    print(f'{row[0]}: 标准分={row[1]}, 加分={row[2]}, 综合分={row[3]}')

# 统计
cursor.execute('SELECT COUNT(*) FROM physical_tests WHERE composite_score >= 90')
print(f'优秀(>=90): {cursor.fetchone()[0]}')
cursor.execute('SELECT COUNT(*) FROM physical_tests WHERE composite_score >= 80 AND composite_score < 90')
print(f'良好(80-90): {cursor.fetchone()[0]}')

conn.close()
