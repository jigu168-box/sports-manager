import sqlite3
import json
import sys

grade = sys.argv[1] if len(sys.argv) > 1 else "小学二年级"
gender = sys.argv[2] if len(sys.argv) > 2 else "女"
item_code = sys.argv[3] if len(sys.argv) > 3 else "skip_rope"

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT item_name, item_code, scoring_criteria 
    FROM national_standard_items 
    WHERE grade=? AND gender=? AND item_code=?
''', (grade, gender, item_code))

row = cursor.fetchone()

if row:
    print(f"年级: {grade}")
    print(f"性别: {gender}")
    print(f"项目: {row[0]} ({row[1]})")
    print()
    
    criteria = json.loads(row[2])
    print("评分标准:")
    print(f"  优秀(100分): {criteria.get('excellent', {})}")
    print(f"  良好(85分):  {criteria.get('good', {})}")
    print(f"  及格(60分):  {criteria.get('pass', {})}")
else:
    print(f"未找到数据: {grade} {gender} {item_code}")

conn.close()
