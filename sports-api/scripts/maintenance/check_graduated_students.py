#!/usr/bin/env python3
"""检查毕业学生的数据状态"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text


db = SessionLocal()

print("=" * 70)
print("毕业学生状态检查")
print("=" * 70)

# 1. 检查毕业学生的关联记录
print("\n1. 毕业学生的班级关联记录")
print("-" * 50)
result = db.execute(text('''
    SELECT 
        scr.student_id, 
        s.real_name,
        scr.academic_year, 
        scr.is_current, 
        scr.status as relation_status,
        s.status as student_status,
        c.class_name,
        c.grade
    FROM student_class_relations scr
    JOIN students s ON scr.student_id = s.id
    LEFT JOIN classes c ON scr.class_id = c.id
    WHERE s.status = 'graduated'
    ORDER BY scr.student_id, scr.academic_year
    LIMIT 20
''')).fetchall()

print("学生ID | 姓名 | 学年 | is_current | 关联状态 | 学生状态 | 班级名 | 年级")
for r in result:
    print(f"{r[0]:5} | {r[1]:6} | {r[2]:10} | {r[3]:10} | {r[4]:10} | {r[5]:8} | {r[6] or '无'} | {r[7] or '无'}")

# 2. 检查毕业学生是否在新学年有关联
print("\n2. 毕业学生在新学年(2026-2027)的关联")
print("-" * 50)
result = db.execute(text('''
    SELECT COUNT(*) 
    FROM student_class_relations scr
    JOIN students s ON scr.student_id = s.id
    WHERE s.status = 'graduated'
    AND scr.academic_year = '2026-2027'
''')).scalar()
print(f"毕业学生在新学年的关联数: {result}")

# 3. 检查六年级学生的具体情况
print("\n3. 六年级学生的关联情况（按年级编码16筛选）")
print("-" * 50)
result = db.execute(text('''
    SELECT 
        scr.student_id, 
        s.real_name,
        scr.academic_year, 
        scr.is_current, 
        scr.status,
        c.grade,
        c.class_name
    FROM student_class_relations scr
    JOIN students s ON scr.student_id = s.id
    JOIN classes c ON scr.class_id = c.id
    WHERE c.grade_code = '16'
    ORDER BY scr.student_id, scr.academic_year
    LIMIT 10
''')).fetchall()

for r in result:
    print(f"学生:{r[1]} | 学年:{r[2]} | is_current:{r[3]} | 状态:{r[4]} | 年级:{r[5]} | 班级:{r[6]}")

db.close()
print("\n✅ 检查完成")
