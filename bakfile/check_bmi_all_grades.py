#!/usr/bin/env python3
"""
检查所有年级的BMI评分表，看是否有更多分数等级
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

cursor.execute("""
    SELECT DISTINCT grade, gender, scoring_table
    FROM national_standard_items
    WHERE item_code='bmi'
    ORDER BY grade, gender
""")

for row in cursor.fetchall():
    grade, gender, scoring_table_json = row
    table = json.loads(scoring_table_json)
    
    print(f"\n{grade} {gender}:")
    print(f"  分数等级数: {len(table)}")
    
    sorted_scores = sorted([int(k) for k in table.keys()], reverse=True)
    for score in sorted_scores:
        print(f"  {score}分: {table[str(score)]}")

conn.close()
