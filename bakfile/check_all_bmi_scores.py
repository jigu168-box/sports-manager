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
    print(f'BMI评分表有 {len(table)} 个分数等级:')
    print(sorted([int(k) for k in table.keys()], reverse=True))
    print('\n完整评分表:')
    for score in sorted([int(k) for k in table.keys()], reverse=True):
        print(f'{score}分: {table[str(score)]}')

conn.close()
