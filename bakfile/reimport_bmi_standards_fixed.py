#!/usr/bin/env python3
"""
重新导入BMI评分标准（正确处理多个80分等级）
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
    
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    # 按年级组织数据
    for grade_short, grade_full in grade_columns.items():
        # 使用列表存储，因为可能有多个80分等级
        score_entries = []
        
        for row in rows:
            level = row['等级']
            score = row['单项得分']
            value = row[grade_short]
            
            if value and value.strip():
                score_entries.append({
                    'level': level,
                    'score': score,
                    'value': value.strip()
                })
        
        if score_entries:
            # 构建评分表：将所有条件按分数组织
            # 对于80分，需要包含低体重和超重两个条件
            scoring_table = {}
            
            for entry in score_entries:
                score = entry['score']
                value = entry['value']
                level = entry['level']
                
                # 如果这个分数已经存在，需要合并（用于80分的情况）
                if score in scoring_table:
                    # 已存在，添加到列表中（稍后处理）
                    if not isinstance(scoring_table[score], list):
                        scoring_table[score] = [scoring_table[score]]
                    scoring_table[score].append({'level': level, 'value': value})
                else:
                    scoring_table[score] = {'level': level, 'value': value}
            
            # 转换为最终格式
            final_table = {}
            for score, data in scoring_table.items():
                if isinstance(data, list):
                    # 多个条件（如低体重80分和超重80分）
                    # 将它们合并为一个字符串，用分号分隔
                    values = [d['value'] for d in data]
                    final_table[score] = ';'.join(values)
                else:
                    final_table[score] = data['value']
            
            # 转换为JSON
            scoring_table_json = json.dumps(final_table, ensure_ascii=False)
            
            # 更新数据库
            cursor.execute("""
                UPDATE national_standard_items
                SET scoring_table = ?
                WHERE grade = ? AND gender = ? AND item_code = 'bmi'
            """, (scoring_table_json, grade_full, gender))
            
            affected = cursor.rowcount
            if affected > 0:
                print(f'  更新 {grade_full} {gender}: {len(final_table)}个分数等级')
                # 显示详情
                for score in sorted([int(k) for k in final_table.keys()], reverse=True):
                    print(f'    {score}分: {final_table[str(score)]}')
            else:
                print(f'  警告: 未找到记录 {grade_full} {gender}')

# 导入男生BMI标准
import_bmi_standards('国家学生体质健康标准/男生BMI评分标准.csv', '男')

# 导入女生BMI标准
import_bmi_standards('国家学生体质健康标准/女生BMI评分标准.csv', '女')

conn.commit()

# 验证李浩宇的BMI
print('\n\n=== 验证李浩宇的BMI评分 ===')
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
        print(f'  {score}分: {criterion}')

conn.close()
print('\n导入完成！')
