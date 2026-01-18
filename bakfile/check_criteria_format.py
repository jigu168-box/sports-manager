import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT scoring_criteria 
    FROM national_standard_items 
    WHERE grade="小学三年级" AND gender="女" AND item_code="skip_rope"
''')

row = cursor.fetchone()
criteria = json.loads(row[0])

print("完整的 scoring_criteria 数据:")
print(json.dumps(criteria, indent=2, ensure_ascii=False))

print("\n解析 excellent 字段:")
excellent = criteria.get('excellent', {})
print(f"  类型: {type(excellent)}")
print(f"  内容: {excellent}")

if isinstance(excellent, dict):
    print(f"  keys: {list(excellent.keys())}")
    if 'value' in excellent:
        print(f"  value 字段: {excellent['value']} (类型: {type(excellent['value'])})")
    if 'min_count' in excellent:
        print(f"  min_count 字段: {excellent['min_count']}")

conn.close()
