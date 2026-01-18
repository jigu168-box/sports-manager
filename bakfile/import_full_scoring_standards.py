"""
导入完整的国家标准评分表（包含所有分数档位）
"""
import sqlite3
import csv
import json
import os

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 删除旧的评分标准表
cursor.execute('DROP TABLE IF EXISTS national_standard_items')

# 创建新的评分标准表（包含完整分数档位）
cursor.execute('''
CREATE TABLE national_standard_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id INTEGER NOT NULL DEFAULT 2,
    item_code VARCHAR(50) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    scoring_table JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 年级映射
grade_mapping = {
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
    '大一': '大学一年级',
    '大二': '大学二年级',
    '大三': '大学三年级',
    '大四': '大学四年级'
}

# CSV文件映射
csv_files = {
    'bmi': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-1男生体重指数（BMI）单项评分表.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-2女生体重指数（BMI）单项评分表单位（千克 米2）.csv',
        'name': '体重指数(BMI)'
    },
    'vital_capacity': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-3男生肺活量单项评分表（单位 毫升）.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-4女生肺活量单项评分表（单位 毫升）.csv',
        'name': '肺活量'
    },
    'run_50m': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-5 男生50米跑单项评分表（单位 秒）.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-6  女生50米跑单项评分表（单位 秒）.csv',
        'name': '50米跑'
    },
    'sit_and_reach': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-7  男生坐位体前屈单项评分表（单位 厘米）.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-8  女生坐位体前屈单项评分表（单位 厘米）.csv',
        'name': '坐位体前屈'
    },
    'skip_rope': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-9  男生一分钟跳绳单项评分表（单位 次）.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-10  女生一分钟跳绳单项评分表（单位 次）.csv',
        'name': '一分钟跳绳'
    },
    'standing_long_jump': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-11  男生立定跳远单项评分表（单位 厘米）.csv',
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-12  女生立定跳远单项评分表（单位 厘米）.csv',
        'name': '立定跳远'
    },
    'pull_up': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-13  男生一分钟仰卧起坐、引体向上单项评分表（单位 次.csv',
        'name': '引体向上'
    },
    'sit_up': {
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-14  女生一分钟仰卧起坐单项评分表（单位 次）.csv',
        'name': '一分钟仰卧起坐'
    },
    'run_1000m': {
        'male': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-15  男生耐力跑单项评分表（单位 分·秒）.csv',
        'name': '1000米跑'
    },
    'run_800m': {
        'female': '国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-16  女生耐力跑单项评分表（单位 分·秒）.csv',
        'name': '800米跑'
    }
}

def parse_csv_file(filepath):
    """解析CSV文件，返回评分表数据"""
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)
    
    # 第一行是表头（年级）
    header = rows[0]
    grades = []
    for i, cell in enumerate(header[2:]):  # 跳过前两列（等级、得分）
        if cell and cell.strip():
            grades.append((i + 2, cell.strip()))
    
    # 解析数据行
    scoring_data = {}
    for row in rows[2:]:  # 跳过前两行
        if len(row) < 2:
            continue
        
        score_str = row[1].strip()
        if not score_str:
            continue
        
        try:
            score = int(score_str)
        except:
            continue
        
        # 读取各年级的成绩标准
        for col_idx, grade in grades:
            if col_idx < len(row):
                value = row[col_idx].strip()
                if value:
                    if grade not in scoring_data:
                        scoring_data[grade] = {}
                    scoring_data[grade][score] = value
    
    return scoring_data

# 处理每个项目
total_inserted = 0
for item_code, config in csv_files.items():
    item_name = config['name']
    
    for gender_key in ['male', 'female']:
        if gender_key not in config:
            continue
        
        filepath = config[gender_key]
        if not os.path.exists(filepath):
            print(f'文件不存在: {filepath}')
            continue
        
        print(f'处理: {item_name} - {gender_key}')
        
        # 解析CSV
        scoring_data = parse_csv_file(filepath)
        
        # 插入数据库
        gender_cn = '男' if gender_key == 'male' else '女'
        
        for grade_short, scores in scoring_data.items():
            grade_full = grade_mapping.get(grade_short, grade_short)
            
            # 转换为JSON
            scoring_table = json.dumps(scores, ensure_ascii=False)
            
            cursor.execute('''
                INSERT INTO national_standard_items 
                (item_code, item_name, grade, gender, scoring_table)
                VALUES (?, ?, ?, ?, ?)
            ''', (item_code, item_name, grade_full, gender_cn, scoring_table))
            
            total_inserted += 1

conn.commit()
print(f'\n成功导入 {total_inserted} 条评分标准')

# 验证
cursor.execute('SELECT COUNT(*) FROM national_standard_items')
print(f'数据库中共有 {cursor.fetchone()[0]} 条记录')

# 查看示例
cursor.execute('''
    SELECT grade, gender, scoring_table 
    FROM national_standard_items 
    WHERE item_code='vital_capacity' AND grade='小学五年级' AND gender='男'
''')
result = cursor.fetchone()
if result:
    print(f'\n示例：五年级男生肺活量评分表')
    scores = json.loads(result[2])
    for score in sorted(scores.keys(), reverse=True):
        print(f'{score}分: {scores[score]}ml')

conn.close()
