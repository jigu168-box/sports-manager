#!/usr/bin/env python3
"""检查六年级的composite_score"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

result = db.execute(text('''
    SELECT pt.id, pt.total_score, pt.bonus_score, pt.composite_score, pt.grade
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
    LIMIT 10
''')).fetchall()

print("六年级体测记录的分数列:")
for r in result:
    print(f"ID: {r[0]}, total_score: {r[1]}, bonus_score: {r[2]}, composite_score: {r[3]}, grade: {r[4]}")

db.close()
