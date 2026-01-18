import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT scoring_table 
    FROM national_standard_items 
    WHERE grade='小学五年级' AND gender='男' AND item_code='bmi'
''')

result = cursor.fetchone()
if result:
    table = json.loads(result[0])
    print('小学五年级男生BMI评分表:')
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        print(f'{score}分: {table[str(score)]}')
    
    print('\n测试王哈图 BMI=24.0:')
    bmi = 24.0
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        criterion = table[str(score)]
        conditions = criterion.split(';')
        
        for cond in conditions:
            cond = cond.strip()
            
            if '~' in cond:
                min_val, max_val = map(float, cond.split('~'))
                if min_val <= bmi <= max_val:
                    print(f'  {score}分 ({cond}): ✓ 匹配')
            elif '≤' in cond:
                threshold = float(cond.replace('≤', ''))
                if bmi <= threshold:
                    print(f'  {score}分 ({cond}): ✓ 匹配')
            elif '≥' in cond:
                threshold = float(cond.replace('≥', ''))
                if bmi >= threshold:
                    print(f'  {score}分 ({cond}): ✓ 匹配')

conn.close()
