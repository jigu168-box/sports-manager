"""
使用新的阶梯式评分方法重新计算所有学生成绩
包含正确的权重计算
"""
import sqlite3
import json
import sys
import os

# 添加权重配置
sys.path.insert(0, os.path.dirname(__file__))
from item_weights_config import get_item_weights

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

def get_score_from_table(value, scoring_table, is_reverse=False):
    """
    从评分表中查找对应的分数（阶梯式评分）
    
    Args:
        value: 实际成绩
        scoring_table: 评分表 {100: '2900', 95: '2800', ...} 或 {100: '14.4~21.4', 80: '≤14.3;21.5~24.1', 60: '≥24.2'}
        is_reverse: 是否反向评分（跑步类项目，成绩越小越好）
    
    Returns:
        分数（整数）
    """
    if value is None or not scoring_table:
        return None
    
    # 按分数排序（从高到低）
    sorted_scores = sorted([int(k) for k in scoring_table.keys()], reverse=True)
    
    # 检查是否是BMI类型的范围格式
    first_value = scoring_table[str(sorted_scores[0])]
    is_range_format = '~' in first_value or '≤' in first_value or '≥' in first_value or ';' in first_value
    
    if is_range_format:
        # BMI类型：处理范围和比较符号
        for score in sorted_scores:
            criterion = scoring_table[str(score)]
            
            # 处理多个条件（用分号分隔，如"≤13.4;18.2~20.3"）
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
        # 普通数值格式：转换为数值
        score_values = {}
        for score_str, value_str in scoring_table.items():
            try:
                score = int(score_str)
                val = float(value_str)
                score_values[score] = val
            except:
                continue
        
        if not score_values:
            return None
        
        if is_reverse:
            # 反向评分：成绩越小越好（跑步）
            for score in sorted_scores:
                threshold = score_values[score]
                if value <= threshold:
                    return score
            return sorted_scores[-1]
        else:
            # 正向评分：成绩越大越好
            for score in sorted_scores:
                threshold = score_values[score]
                if value >= threshold:
                    return score
            return sorted_scores[-1]

def calculate_bonus(skip_rope, grade, gender, item_score, standards):
    """计算跳绳加分（小学）"""
    if not skip_rope or item_score is None or item_score < 100:
        return 0
    
    # 获取满分标准（100分对应的成绩）
    if '100' not in standards:
        return 0
    
    try:
        excellent = float(standards['100'])
    except:
        return 0
    
    if skip_rope <= excellent:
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

# 年级映射
grade_mapping = {
    '一年级': '小学一年级', '二年级': '小学二年级', '三年级': '小学三年级',
    '四年级': '小学四年级', '五年级': '小学五年级', '六年级': '小学六年级',
    '初一': '初中一年级', '初二': '初中二年级', '初三': '初中三年级',
    '高一': '高中一年级', '高二': '高中二年级', '高三': '高中三年级'
}

# 缓存评分标准
standards_cache = {}

def get_standards(grade, gender):
    """获取评分标准"""
    cache_key = f'{grade}_{gender}'
    if cache_key in standards_cache:
        return standards_cache[cache_key]
    
    full_grade = grade_mapping.get(grade, grade)
    gender_cn = '男' if gender == 'male' else '女'
    
    cursor.execute('''
        SELECT item_code, scoring_table 
        FROM national_standard_items 
        WHERE grade = ? AND gender = ?
    ''', (full_grade, gender_cn))
    
    standards = {}
    for row in cursor.fetchall():
        item_code, table_json = row
        if table_json:
            try:
                standards[item_code] = json.loads(table_json)
            except:
                pass
    
    standards_cache[cache_key] = standards
    return standards

updated = 0
errors = []

for record in records:
    test_id, student_id, gender, grade = record[:4]
    height, weight, vital_capacity, run_50m, run_800m, run_1000m = record[4:10]
    sit_and_reach, standing_long_jump, pull_up, skip_rope, sit_up, run_50m_8x = record[10:16]
    
    try:
        # 获取评分标准
        standards = get_standards(grade, gender)
        
        if not standards:
            errors.append(f'测试ID {test_id}: 未找到评分标准 ({grade} {gender})')
            continue
        
        # 计算各项得分
        scores = []
        item_scores = {}
        
        # BMI
        if height and weight and 'bmi' in standards:
            bmi = weight / ((height / 100) ** 2)
            bmi = round(bmi, 1)  # 保留一位小数，与前端一致
            score = get_score_from_table(bmi, standards['bmi'], False)
            if score:
                scores.append(score)
                item_scores['bmi'] = score
        
        # 肺活量
        if vital_capacity and 'vital_capacity' in standards:
            score = get_score_from_table(vital_capacity, standards['vital_capacity'], False)
            if score:
                scores.append(score)
                item_scores['vital_capacity'] = score
        
        # 50米跑
        if run_50m and 'run_50m' in standards:
            score = get_score_from_table(run_50m, standards['run_50m'], True)
            if score:
                scores.append(score)
                item_scores['run_50m'] = score
        
        # 坐位体前屈
        if sit_and_reach and 'sit_and_reach' in standards:
            score = get_score_from_table(sit_and_reach, standards['sit_and_reach'], False)
            if score:
                scores.append(score)
                item_scores['sit_and_reach'] = score
        
        # 跳绳
        skip_rope_score = None
        if skip_rope and 'skip_rope' in standards:
            score = get_score_from_table(skip_rope, standards['skip_rope'], False)
            if score:
                scores.append(score)
                item_scores['skip_rope'] = score
                skip_rope_score = score
        
        # 仰卧起坐
        if sit_up and 'sit_up' in standards:
            score = get_score_from_table(sit_up, standards['sit_up'], False)
            if score:
                scores.append(score)
                item_scores['sit_up'] = score
        
        # 立定跳远
        if standing_long_jump and 'standing_long_jump' in standards:
            score = get_score_from_table(standing_long_jump, standards['standing_long_jump'], False)
            if score:
                scores.append(score)
                item_scores['standing_long_jump'] = score
        
        # 800米/1000米
        if run_800m and 'run_800m' in standards:
            score = get_score_from_table(run_800m, standards['run_800m'], True)
            if score:
                scores.append(score)
                item_scores['run_800m'] = score
        
        if run_1000m and 'run_1000m' in standards:
            score = get_score_from_table(run_1000m, standards['run_1000m'], True)
            if score:
                scores.append(score)
                item_scores['run_1000m'] = score
        
        # 引体向上
        if pull_up and 'pull_up' in standards:
            score = get_score_from_table(pull_up, standards['pull_up'], False)
            if score:
                scores.append(score)
                item_scores['pull_up'] = score
        
        # 计算标准分（使用权重）
        if not scores:
            continue
        
        # 获取该年级性别的权重配置
        weights = get_item_weights(grade, gender)
        
        if not weights:
            print(f'警告: 未找到权重配置 ({grade} {gender})')
            # 如果没有权重配置，使用简单平均
            standard_score = round(sum(scores) / len(scores), 1)
        else:
            # 使用权重计算标准分
            weighted_sum = 0
            total_weight = 0
            
            for item_code, score in item_scores.items():
                weight = weights.get(item_code, 0)
                if weight > 0:
                    weighted_sum += score * weight
                    total_weight += weight
            
            # 如果有缺测项目，需要归一化权重
            # 标准分 = Σ(得分 × 权重) / Σ权重
            if total_weight > 0:
                # 归一化：将实际权重总和调整为1.0
                standard_score = round(weighted_sum / total_weight, 1)
            else:
                standard_score = round(sum(scores) / len(scores), 1)
        
        # 计算加分（小学跳绳）
        bonus = 0
        primary_grades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']
        if grade in primary_grades and skip_rope and skip_rope_score and 'skip_rope' in standards:
            bonus = calculate_bonus(skip_rope, grade, gender, skip_rope_score, standards['skip_rope'])
        
        # 综合分
        composite = round(standard_score + bonus, 1)
        
        # 更新数据库
        cursor.execute('''
            UPDATE physical_tests 
            SET total_score = ?, bonus_score = ?, composite_score = ?
            WHERE id = ?
        ''', (standard_score, bonus, composite, test_id))
        
        updated += 1
        
    except Exception as e:
        errors.append(f'测试ID {test_id}: {str(e)}')

conn.commit()
print(f'成功更新 {updated} 条记录')

if errors:
    print(f'\n错误 ({len(errors)} 条):')
    for err in errors[:10]:
        print(f'  {err}')

# 验证王哈图的成绩
cursor.execute("""
    SELECT s.real_name, pt.total_score, pt.bonus_score, pt.composite_score 
    FROM physical_tests pt 
    JOIN students s ON pt.student_id = s.id 
    WHERE s.real_name = '王哈图'
""")
result = cursor.fetchone()
if result:
    print(f'\n验证：{result[0]} - 标准分={result[1]}, 加分={result[2]}, 综合分={result[3]}')

# 统计
cursor.execute('SELECT COUNT(*) FROM physical_tests WHERE composite_score >= 90')
excellent = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM physical_tests WHERE composite_score >= 80 AND composite_score < 90')
good = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM physical_tests WHERE test_date IS NOT NULL')
total = cursor.fetchone()[0]

print(f'\n全校统计:')
print(f'已测: {total}')
print(f'优秀(>=90): {excellent} ({excellent/total*100:.1f}%)')
print(f'良好(80-90): {good} ({good/total*100:.1f}%)')

conn.close()
