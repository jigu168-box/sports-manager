#!/usr/bin/env python3
"""
导入国家标准评分表数据
从CSV文件导入完整的评分标准
"""
import sqlite3
import csv
import json
import os
import re

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 年级名称映射 (数据库 -> CSV列名)
GRADE_MAP = {
    '小学一年级': ['一年级'],
    '小学二年级': ['二年级'],
    '小学三年级': ['三年级'],
    '小学四年级': ['四年级'],
    '小学五年级': ['五年级'],
    '小学六年级': ['六年级'],
    '初中一年级': ['初一'],
    '初中二年级': ['初二'],
    '初中三年级': ['初三'],
    '高中一年级': ['高一'],
    '高中二年级': ['高二'],
    '高中三年级': ['高三'],
    '大学一年级': ['大一', '大学', '大二'],  # 大一大二合并为"大学"或"大二"列
    '大学二年级': ['大二', '大学', '大一'],
    '大学三年级': ['大三', '大学', '大四'],  # 大三大四合并为"大学"或"大四"列
    '大学四年级': ['大四', '大学', '大三']
}

# 评分表文件映射
SCORING_FILES = {
    'bmi': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-1男生体重指数（BMI）单项评分表.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-2女生体重指数（BMI）单项评分表单位（千克 米2）.csv'
    },
    'vital_capacity': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-3男生肺活量单项评分表（单位 毫升）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-4女生肺活量单项评分表（单位 毫升）.csv'
    },
    'run_50m': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-5 男生50米跑单项评分表（单位 秒）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-6  女生50米跑单项评分表（单位 秒）.csv'
    },
    'sit_and_reach': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-7  男生坐位体前屈单项评分表（单位 厘米）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-8  女生坐位体前屈单项评分表（单位 厘米）.csv'
    },
    'skip_rope': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-9  男生一分钟跳绳单项评分表（单位 次）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-10  女生一分钟跳绳单项评分表（单位 次）.csv'
    },
    'standing_long_jump': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-11  男生立定跳远单项评分表（单位 厘米）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-12  女生立定跳远单项评分表（单位 厘米）.csv'
    },
    'pull_up': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-13  男生一分钟仰卧起坐、引体向上单项评分表（单位 次.csv'
    },
    'sit_up': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-13  男生一分钟仰卧起坐、引体向上单项评分表（单位 次.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-14  女生一分钟仰卧起坐单项评分表（单位 次）.csv'
    },
    'run_1000m': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-15  男生耐力跑单项评分表（单位 分·秒）.csv'
    },
    'run_800m': {
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-16  女生耐力跑单项评分表（单位 分·秒）.csv'
    },
    'run_50m_8': {
        '男': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-15  男生耐力跑单项评分表（单位 分·秒）.csv',
        '女': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-16  女生耐力跑单项评分表（单位 分·秒）.csv'
    }
}

def read_scoring_csv(filepath):
    """读取评分表CSV文件"""
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            lines = content.strip().split('\n')
            if len(lines) < 2:
                return None
            
            # 手动解析CSV（因为格式可能不规范）
            rows = []
            for line in lines:
                row = [cell.strip() for cell in line.split(',')]
                rows.append(row)
            
            return rows
    except Exception as e:
        print(f"  ✗ 读取失败: {e}")
        return None

def parse_scoring_data(csv_rows, grade_col_names):
    """
    解析评分数据，提取优秀、良好、及格标准
    grade_col_names: 可能的年级列名列表（按优先级）
    """
    if not csv_rows or len(csv_rows) < 2:
        return None
    
    # 第一行是表头
    headers = csv_rows[0]
    
    # 查找年级对应的列索引（尝试多个可能的列名）
    grade_col_idx = None
    for col_name in grade_col_names:
        for idx, header in enumerate(headers):
            if col_name in header:
                grade_col_idx = idx
                break
        if grade_col_idx is not None:
            break
    
    if grade_col_idx is None:
        return None
    
    # 提取评分标准
    criteria = {}
    
    for row in csv_rows[1:]:
        if len(row) <= grade_col_idx:
            continue
        
        level = row[0] if len(row) > 0 else ''
        score = row[1] if len(row) > 1 else ''
        value = row[grade_col_idx] if len(row) > grade_col_idx else ''
        
        if not value or value == '':
            continue
        
        # 根据等级和分数确定标准类型
        # 处理分数可能是字符串或浮点数
        score_str = str(score).replace('.0', '')
        
        if '优秀' in level or score_str in ['100', '90', '100.0', '90.0']:
            if 'excellent' not in criteria:
                criteria['excellent'] = {'value': value}
        elif '良好' in level or score_str in ['80', '80.0']:
            if 'good' not in criteria:
                criteria['good'] = {'value': value}
        elif '及格' in level or score_str in ['60', '60.0']:
            if 'pass' not in criteria:
                criteria['pass'] = {'value': value}
        elif '正常' in level and score_str in ['100', '100.0']:  # BMI的"正常"等级
            if 'excellent' not in criteria:
                criteria['excellent'] = {'value': value}
        elif '低体重' in level and score_str in ['80', '80.0']:  # BMI的"低体重"等级
            if 'good' not in criteria:
                criteria['good'] = {'value': value}
        elif '肥胖' in level and score_str in ['60', '60.0']:  # BMI的"肥胖"等级
            if 'pass' not in criteria:
                criteria['pass'] = {'value': value}
    
    return criteria if criteria else None

print("开始导入评分标准数据...")
print("=" * 60)

# 获取所有测试项目
cursor.execute("""
    SELECT id, item_code, item_name, grade, gender 
    FROM national_standard_items 
    ORDER BY grade, gender, sort_order
""")

items = cursor.fetchall()
updated_count = 0
skipped_count = 0

for item_id, item_code, item_name, grade, gender in items:
    # 获取CSV中的年级名称（可能有多个候选）
    grade_col_names = GRADE_MAP.get(grade)
    if not grade_col_names:
        print(f"[SKIP] {grade} {gender} {item_name}: 未知年级")
        skipped_count += 1
        continue
    
    # 获取评分文件
    if item_code not in SCORING_FILES:
        print(f"[SKIP] {grade} {gender} {item_name}: 无评分表配置")
        skipped_count += 1
        continue
    
    gender_files = SCORING_FILES[item_code]
    if gender not in gender_files:
        print(f"[SKIP] {grade} {gender} {item_name}: 无对应性别评分表")
        skipped_count += 1
        continue
    
    filepath = gender_files[gender]
    
    # 读取评分表
    csv_rows = read_scoring_csv(filepath)
    if not csv_rows:
        print(f"[SKIP] {grade} {gender} {item_name}: 读取文件失败")
        skipped_count += 1
        continue
    
    # 解析评分标准
    criteria = parse_scoring_data(csv_rows, grade_col_names)
    
    if criteria:
        criteria_json = json.dumps(criteria, ensure_ascii=False)
        cursor.execute(
            "UPDATE national_standard_items SET scoring_criteria = ? WHERE id = ?",
            (criteria_json, item_id)
        )
        print(f"[OK] {grade} {gender} {item_name}: {criteria}")
        updated_count += 1
    else:
        print(f"[SKIP] {grade} {gender} {item_name}: 未找到评分数据")
        skipped_count += 1

conn.commit()
conn.close()

print("=" * 60)
print(f"导入完成！")
print(f"  成功更新: {updated_count} 项")
print(f"  跳过: {skipped_count} 项")
