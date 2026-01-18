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
    print('BMI评分表 (小学五年级男):')
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        print(f'{score}分: {table[str(score)]}')
    
    print('\n测试 BMI=24.0:')
    bmi = 24.0
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        criterion = table[str(score)]
        print(f'  检查 {score}分 ({criterion}): ', end='')
        
        if '~' in criterion:
            min_val, max_val = map(float, criterion.split('~'))
            if min_val <= bmi <= max_val:
                print(f'✓ 匹配 ({min_val} <= {bmi} <= {max_val})')
            else:
                print(f'✗ 不匹配')
        elif '≤' in criterion:
            threshold = float(criterion.replace('≤', ''))
            if bmi <= threshold:
                print(f'✓ 匹配 ({bmi} <= {threshold})')
            else:
                print(f'✗ 不匹配 ({bmi} > {threshold})')
        elif '≥' in criterion:
            threshold = float(criterion.replace('≥', ''))
            if bmi >= threshold:
                print(f'✓ 匹配 ({bmi} >= {threshold})')
            else:
                print(f'✗ 不匹配 ({bmi} < {threshold})')

conn.close()
