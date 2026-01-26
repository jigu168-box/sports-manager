#!/usr/bin/env python3
"""
修复体测记录的班级关联
问题：physical_tests表中的class_id指向不存在的班级
解决：根据学生的当前班级关联来更新physical_tests的class_id
"""

from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

print("=" * 60)
print("修复体测记录的班级关联")
print("=" * 60)

# 1. 检查当前问题
print("\n1. 当前体测记录的班级关联情况:")
result = db.execute(text('''
    SELECT 
        COUNT(*) as total_tests,
        SUM(CASE WHEN c.id IS NULL THEN 1 ELSE 0 END) as orphaned_tests
    FROM physical_tests pt
    LEFT JOIN classes c ON pt.class_id = c.id
''')).fetchone()

total_tests = result[0]
orphaned_tests = result[1]
print(f"  总体测记录: {total_tests}")
print(f"  孤立记录(class_id无效): {orphaned_tests}")

if orphaned_tests == 0:
    print("\n✅ 所有体测记录的班级关联正常，无需修复")
    db.close()
    exit()

# 2. 通过学生的当前班级关联来修复
print("\n2. 开始修复...")

# 获取学生ID到当前班级ID的映射
student_class_map = db.execute(text('''
    SELECT student_id, class_id 
    FROM student_class_relations 
    WHERE is_current = 1 AND status = 'active'
''')).fetchall()

student_to_class = {row[0]: row[1] for row in student_class_map}
print(f"  找到 {len(student_to_class)} 个学生-班级映射")

# 获取所有需要修复的体测记录
orphaned_tests = db.execute(text('''
    SELECT pt.id, pt.student_id, pt.class_id
    FROM physical_tests pt
    LEFT JOIN classes c ON pt.class_id = c.id
    WHERE c.id IS NULL
''')).fetchall()

fixed_count = 0
not_found = 0

for test_id, student_id, old_class_id in orphaned_tests:
    new_class_id = student_to_class.get(student_id)
    
    if new_class_id:
        db.execute(text('''
            UPDATE physical_tests SET class_id = :new_class_id WHERE id = :test_id
        '''), {'new_class_id': new_class_id, 'test_id': test_id})
        fixed_count += 1
    else:
        not_found += 1

db.commit()

print(f"\n✅ 修复完成!")
print(f"  修复记录数: {fixed_count}")
print(f"  未找到班级映射的学生记录: {not_found}")

# 3. 验证修复结果
print("\n3. 验证修复结果:")
result = db.execute(text('''
    SELECT c.grade_code, c.grade, COUNT(*) as cnt
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    GROUP BY c.grade_code, c.grade
    ORDER BY c.grade_code
''')).fetchall()

print("  各年级体测记录统计:")
for row in result:
    print(f"    年级编码: {row[0]}, 年级: {row[1]}, 记录数: {row[2]}")

# 检查六年级
grade6_result = db.execute(text('''
    SELECT COUNT(*) FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
''')).scalar()
print(f"\n  六年级体测记录数: {grade6_result}")

db.close()
