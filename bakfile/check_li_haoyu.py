#!/usr/bin/env python3
"""
检查李浩宇的BMI评分
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查询李浩宇
cursor.execute("""
    SELECT pt.*, s.real_name, s.gender, c.grade
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE s.real_name = '李浩宇'
""")

row = cursor.fetchone()
if not row:
    print("未找到李浩宇的记录")
    conn.close()
    exit()

columns = [desc[0] for desc in cursor.description]
data = dict(zip(columns, row))

print("=== 李浩宇详细信息 ===\n")
print(f"姓名: {data['real_name']}")
print(f"性别: {data['gender']}")
print(f"年级: {data['grade']}")
print(f"身高: {data['height']}cm")
print(f"体重: {data['weight']}kg")

# 计算BMI
if data['height'] and data['weight']:
    bmi = data['weight'] / ((data['height']/100)**2)
    print(f"BMI: {bmi:.1f}")
    
    # 获取评分标准
    grade_mapping = {
        '一年级': '小学一年级', '二年级': '小学二年级', '三年级': '小学三年级',
        '四年级': '小学四年级', '五年级': '小学五年级', '六年级': '小学六年级',
        '初一': '初中一年级', '初二': '初中二年级', '初三': '初中三年级',
        '高一': '高中一年级', '高二': '高中二年级', '高三': '高中三年级'
    }
    
    full_grade = grade_mapping.get(data['grade'], data['grade'])
    gender_cn = '男' if data['gender'] == 'male' else '女'
    
    cursor.execute("""
        SELECT scoring_table
        FROM national_standard_items
        WHERE grade=? AND gender=? AND item_code='bmi'
    """, (full_grade, gender_cn))
    
    result = cursor.fetchone()
    if result:
        bmi_table = json.loads(result[0])
        print(f"\nBMI评分表 ({full_grade} {gender_cn}):")
        for score in sorted([int(k) for k in bmi_table.keys()], reverse=True):
            print(f"  {score}分: {bmi_table[str(score)]}")
        
        # 测试BMI评分
        print(f"\n测试 BMI={bmi:.1f}:")
        
        sorted_scores = sorted([int(k) for k in bmi_table.keys()], reverse=True)
        matched_score = None
        
        for score in sorted_scores:
            criterion = bmi_table[str(score)]
            print(f"  检查 {score}分 ({criterion}): ", end='')
            
            # 处理多个条件（用分号分隔）
            conditions = criterion.split(';')
            matched = False
            
            for cond in conditions:
                cond = cond.strip()
                
                # 处理范围格式
                if '~' in cond:
                    min_val, max_val = map(float, cond.split('~'))
                    if min_val <= bmi <= max_val:
                        print(f"✓ 匹配条件 '{cond}' ({min_val} <= {bmi:.1f} <= {max_val})")
                        matched_score = score
                        matched = True
                        break
                
                # 处理小于等于
                elif '≤' in cond:
                    threshold = float(cond.replace('≤', ''))
                    if bmi <= threshold:
                        print(f"✓ 匹配条件 '{cond}' ({bmi:.1f} <= {threshold})")
                        matched_score = score
                        matched = True
                        break
                
                # 处理大于等于
                elif '≥' in cond:
                    threshold = float(cond.replace('≥', ''))
                    if bmi >= threshold:
                        print(f"✓ 匹配条件 '{cond}' ({bmi:.1f} >= {threshold})")
                        matched_score = score
                        matched = True
                        break
            
            if not matched:
                print("✗ 不匹配")
            
            if matched_score:
                break
        
        if matched_score is None:
            matched_score = sorted_scores[-1]
            print(f"\n仍未匹配，使用最低分: {matched_score}分")
        
        print(f"\n最终BMI得分: {matched_score}分")
        print(f"数据库中的标准分: {data['total_score']}")
        
        # 检查是否应该是80分
        if matched_score != 80:
            print(f"\n⚠️ 警告: 计算得分为{matched_score}分，但用户认为应该是80分")
            print(f"请检查BMI值 {bmi:.1f} 是否应该匹配80分的条件")
    else:
        print(f"\n未找到BMI评分标准 ({full_grade} {gender_cn})")

conn.close()
