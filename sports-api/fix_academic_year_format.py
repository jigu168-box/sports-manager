#!/usr/bin/env python3
"""修复 student_class_relations 表中的 academic_year 格式"""
from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

# 首先检查当前数据
result = db.execute(text('''
    SELECT DISTINCT scr.academic_year as scr_year, c.academic_year as class_year
    FROM student_class_relations scr
    JOIN classes c ON scr.class_id = c.id
''')).fetchall()

print("当前数据对比:")
print("student_class_relations.academic_year | classes.academic_year")
print("-" * 60)
for r in result:
    print(f"{r[0]} | {r[1]}")

# 修复：将 student_class_relations 的 academic_year 更新为与 classes 表一致
print("\n正在修复 student_class_relations.academic_year...")

result = db.execute(text('''
    UPDATE student_class_relations 
    SET academic_year = (
        SELECT c.academic_year 
        FROM classes c 
        WHERE c.id = student_class_relations.class_id
    )
    WHERE EXISTS (
        SELECT 1 FROM classes c 
        WHERE c.id = student_class_relations.class_id
    )
'''))

db.commit()

print(f"已更新 {result.rowcount} 条记录")

# 验证修复结果
result = db.execute(text('''
    SELECT academic_year, is_current, status, COUNT(*) as cnt
    FROM student_class_relations
    GROUP BY academic_year, is_current, status
    ORDER BY academic_year
''')).fetchall()

print("\n修复后的 student_class_relations:")
print("academic_year | is_current | status | count")
print("-" * 50)
for r in result:
    print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

db.close()
print("\n✅ 修复完成！")
