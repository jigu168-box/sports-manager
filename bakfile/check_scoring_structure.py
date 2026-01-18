import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

cursor.execute("""
    SELECT scoring_criteria 
    FROM national_standard_items 
    WHERE grade='小学五年级' AND gender='男' AND item_code='vital_capacity'
""")

result = cursor.fetchone()
if result:
    criteria = json.loads(result[0])
    print(json.dumps(criteria, indent=2, ensure_ascii=False))
else:
    print('未找到数据')

conn.close()
