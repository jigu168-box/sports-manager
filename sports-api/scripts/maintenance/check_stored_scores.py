#!/usr/bin/env python3
"""检查六年级存储的分数"""
from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

# 检查六年级测试记录中存储的分数
result = db.execute(text('''
    SELECT pt.id, pt.item_scores, pt.total_score, pt.grade
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
    LIMIT 5
''')).fetchall()

print("六年级测试记录中存储的分数:")
for r in result:
    print(f"ID: {r[0]}")
    print(f"  item_scores: {r[1]}")
    print(f"  total_score: {r[2]}")
    print(f"  grade: {r[3]}")
    print()

db.close()
