#!/usr/bin/env python3
"""
全面分析数据一致性问题
找出所有数据不一致的根本原因
"""

import sqlite3

def analyze_data_consistency():
    """分析数据一致性"""
    print("=== 全面数据一致性分析 ===")
    
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()
    
    # 1. 分析学生总数
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    print(f"学生总数: {total_students}")
    
    # 2. 分析班级总数
    cursor.execute("SELECT COUNT(*) FROM classes")
    total_classes = cursor.fetchone()[0]
    print(f"班级总数: {total_classes}")
    
    # 3. 分析关联记录总数
    cursor.execute("SELECT COUNT(*) FROM student_class_relations")
    total_relations = cursor.fetchone()[0]
    print(f"关联记录总数: {total_relations}")
    
    # 4. 分析当前有效关联
    cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
    current_relations = cursor.fetchone()[0]
    print(f"当前有效关联: {current_relations}")
    
    # 5. 分析重复关联问题
    cursor.execute("""
    SELECT student_id, COUNT(*) as count
    FROM student_class_relations 
    WHERE is_current = 1
    GROUP BY student_id
    HAVING COUNT(*) > 1
    """)
    duplicate_students = cursor.fetchall()
    print(f"有重复关联的学生数: {len(duplicate_students)}")
    
    # 6. 分析没有关联的学生
    cursor.execute("""
    SELECT COUNT(*)
    FROM students s
    WHERE NOT EXISTS (
        SELECT 1 FROM student_class_relations scr 
        WHERE scr.student_id = s.id AND scr.is_current = 1
    )
    """)
    unassigned_students = cursor.fetchone()[0]
    print(f"没有班级分配的学生数: {unassigned_students}")
    
    # 7. 分析孤立的关联记录
    cursor.execute("""
    SELECT COUNT(*)
    FROM student_class_relations scr
    WHERE scr.is_current = 1
    AND (
        NOT EXISTS (SELECT 1 FROM students s WHERE s.id = scr.student_id)
        OR NOT EXISTS (SELECT 1 FROM classes c WHERE c.id = scr.class_id)
    )
    """)
    orphaned_relations = cursor.fetchone()[0]
    print(f"孤立的关联记录数: {orphaned_relations}")
    
    # 8. 分析每个班级的学生分布
    print(f"\n=== 各班级学生分布 ===")
    cursor.execute("""
    SELECT c.id, c.class_code, c.class_name, COUNT(scr.student_id) as student_count
    FROM classes c
    LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
    LEFT JOIN students s ON scr.student_id = s.id
    GROUP BY c.id, c.class_code, c.class_name
    ORDER BY c.class_code
    """)
    class_distribution = cursor.fetchall()
    
    print("班级ID | 班级编号 | 班级名称 | 学生数")
    print("-" * 50)
    total_assigned = 0
    for cls in class_distribution:
        class_id, class_code, class_name, student_count = cls
        print(f"{class_id:6d} | {class_code or 'N/A':8s} | {class_name or 'N/A':10s} | {student_count:6d}")
        total_assigned += student_count
    
    print(f"\n通过班级统计的学生总数: {total_assigned}")
    
    # 9. 检查数据逻辑问题
    print(f"\n=== 数据逻辑问题检查 ===")
    
    # 检查是否有学生分配到不存在的班级
    cursor.execute("""
    SELECT COUNT(DISTINCT scr.student_id)
    FROM student_class_relations scr
    WHERE scr.is_current = 1
    AND NOT EXISTS (SELECT 1 FROM classes c WHERE c.id = scr.class_id)
    """)
    students_in_nonexistent_classes = cursor.fetchone()[0]
    print(f"分配到不存在班级的学生数: {students_in_nonexistent_classes}")
    
    # 检查是否有不存在的学生有班级关联
    cursor.execute("""
    SELECT COUNT(*)
    FROM student_class_relations scr
    WHERE scr.is_current = 1
    AND NOT EXISTS (SELECT 1 FROM students s WHERE s.id = scr.student_id)
    """)
    nonexistent_students_with_classes = cursor.fetchone()[0]
    print(f"不存在学生的班级关联数: {nonexistent_students_with_classes}")
    
    conn.close()
    
    # 10. 总结问题
    print(f"\n=== 问题总结 ===")
    problems = []
    
    if duplicate_students:
        problems.append(f"❌ {len(duplicate_students)} 个学生有重复班级关联")
    
    if unassigned_students > 0:
        problems.append(f"❌ {unassigned_students} 个学生没有班级分配")
    
    if orphaned_relations > 0:
        problems.append(f"❌ {orphaned_relations} 条孤立的关联记录")
    
    if students_in_nonexistent_classes > 0:
        problems.append(f"❌ {students_in_nonexistent_classes} 个学生分配到不存在的班级")
    
    if nonexistent_students_with_classes > 0:
        problems.append(f"❌ {nonexistent_students_with_classes} 条无效学生的关联记录")
    
    if total_assigned != total_students:
        problems.append(f"❌ 学生总数不匹配: 实际{total_students} vs 分配{total_assigned}")
    
    if problems:
        print("发现以下问题:")
        for problem in problems:
            print(f"  {problem}")
    else:
        print("✅ 数据一致性检查通过")
    
    return len(problems) == 0

if __name__ == "__main__":
    analyze_data_consistency()