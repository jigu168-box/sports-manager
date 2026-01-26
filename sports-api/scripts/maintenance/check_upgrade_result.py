#!/usr/bin/env python3
"""检查升级后的学生班级关联情况"""
from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

print("=" * 70)
print("升级后数据库状态检查")
print("=" * 70)

# 1. 检查 student_class_relations 按学年分布
print("\n1. student_class_relations 按学年分布")
print("-" * 50)
result = db.execute(text('''
    SELECT academic_year, is_current, status, COUNT(*) as cnt
    FROM student_class_relations
    GROUP BY academic_year, is_current, status
    ORDER BY academic_year, is_current DESC
''')).fetchall()

print("academic_year | is_current | status | count")
for r in result:
    print(f"{r[0]:15} | {r[1]:10} | {r[2]:8} | {r[3]}")

# 2. 检查班级按学年分布
print("\n2. classes 按学年分布")
print("-" * 50)
result = db.execute(text('''
    SELECT academic_year, COUNT(*) as cnt
    FROM classes
    GROUP BY academic_year
    ORDER BY academic_year
''')).fetchall()

for r in result:
    print(f"{r[0]}: {r[1]} 个班级")

# 3. 检查毕业学生状态
print("\n3. 学生状态分布")
print("-" * 50)
result = db.execute(text('''
    SELECT status, COUNT(*) as cnt
    FROM students
    GROUP BY status
''')).fetchall()

for r in result:
    print(f"{r[0]}: {r[1]} 人")

# 4. 抽样检查某个学生的关联记录
print("\n4. 抽样学生关联记录（学生ID=1）")
print("-" * 50)
result = db.execute(text('''
    SELECT scr.id, scr.student_id, scr.class_id, scr.academic_year, scr.is_current, scr.status,
           c.class_name, c.grade
    FROM student_class_relations scr
    LEFT JOIN classes c ON scr.class_id = c.id
    WHERE scr.student_id = 1
    ORDER BY scr.academic_year
''')).fetchall()

for r in result:
    print(f"关联ID:{r[0]} 班级:{r[6]} 年级:{r[7]} 学年:{r[3]} is_current:{r[4]} status:{r[5]}")

db.close()
print("\n✅ 检查完成")
