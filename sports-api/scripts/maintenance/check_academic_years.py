#!/usr/bin/env python3
"""检查学生班级关联的学年字段"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

# 检查 student_class_relations 表的 academic_year 值
print("=" * 60)
print("检查 student_class_relations 表的 academic_year 值")
print("=" * 60)

result = db.execute(text('''
    SELECT academic_year, is_current, status, COUNT(*) as cnt
    FROM student_class_relations
    GROUP BY academic_year, is_current, status
    ORDER BY academic_year
''')).fetchall()

print("\nacademic_year | is_current | status | count")
print("-" * 50)
for r in result:
    print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

# 检查班级表的学年
print("\n" + "=" * 60)
print("检查 classes 表的 academic_year 值")
print("=" * 60)

result = db.execute(text('''
    SELECT academic_year, COUNT(*) as cnt
    FROM classes
    GROUP BY academic_year
''')).fetchall()

for r in result:
    print(f"{r[0]}: {r[1]} 个班级")

# 查看总学生数
print("\n" + "=" * 60)
print("学生总数")
print("=" * 60)
result = db.execute(text('SELECT COUNT(*) FROM students')).fetchone()
print(f"学生表总数: {result[0]}")

result = db.execute(text('SELECT COUNT(*) FROM student_class_relations')).fetchone()
print(f"学生班级关联总数: {result[0]}")

db.close()
