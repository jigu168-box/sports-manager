#!/usr/bin/env python3
"""
检查学生人数重叠问题
"""

import sqlite3

def check_student_overlap():
    """检查学生班级关联重叠"""
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    print("=== 检查学生班级关联重叠 ===")
    
    # 检查学生班级关联表
    cursor.execute('''
        SELECT student_id, COUNT(*) as class_count 
        FROM student_class_relations 
        GROUP BY student_id 
        HAVING COUNT(*) > 1
        ORDER BY class_count DESC
    ''')
    
    overlapping_students = cursor.fetchall()
    
    if overlapping_students:
        print(f"发现 {len(overlapping_students)} 个学生有多个班级关联:")
        print("学生ID | 班级数量")
        print("-" * 20)
        
        for student_id, class_count in overlapping_students[:10]:  # 只显示前10个
            print(f"{student_id:6d} | {class_count}")
            
            # 显示该学生的所有班级关联
            cursor.execute('''
                SELECT scr.class_id, c.class_name, c.grade 
                FROM student_class_relations scr
                LEFT JOIN classes c ON scr.class_id = c.id
                WHERE scr.student_id = ?
            ''', (student_id,))
            
            relations = cursor.fetchall()
            for class_id, class_name, grade in relations:
                print(f"       -> 班级ID: {class_id}, 名称: {class_name}, 年级: {grade}")
    else:
        print("✅ 没有发现学生班级关联重叠")
    
    # 检查班级学生人数统计
    print("\n=== 检查班级学生人数统计 ===")
    cursor.execute('''
        SELECT 
            c.id,
            c.class_name,
            c.grade,
            c.current_student_count,
            COUNT(scr.student_id) as actual_count
        FROM classes c
        LEFT JOIN student_class_relations scr ON c.id = scr.class_id
        GROUP BY c.id, c.class_name, c.grade, c.current_student_count
        HAVING c.current_student_count != COUNT(scr.student_id)
        ORDER BY c.id
    ''')
    
    inconsistent_counts = cursor.fetchall()
    
    if inconsistent_counts:
        print(f"发现 {len(inconsistent_counts)} 个班级的学生人数不一致:")
        print("班级ID | 班级名称 | 年级 | 记录人数 | 实际人数")
        print("-" * 60)
        
        for class_id, class_name, grade, recorded_count, actual_count in inconsistent_counts:
            print(f"{class_id:6d} | {class_name:10s} | {grade:6s} | {recorded_count or 0:8d} | {actual_count:8d}")
    else:
        print("✅ 所有班级的学生人数统计一致")
    
    # 检查重复的班级名称
    print("\n=== 检查重复的班级名称 ===")
    cursor.execute('''
        SELECT class_name, grade, COUNT(*) as count
        FROM classes
        GROUP BY class_name, grade
        HAVING COUNT(*) > 1
    ''')
    
    duplicate_classes = cursor.fetchall()
    
    if duplicate_classes:
        print(f"发现 {len(duplicate_classes)} 组重复的班级:")
        print("班级名称 | 年级 | 重复数量")
        print("-" * 30)
        
        for class_name, grade, count in duplicate_classes:
            print(f"{class_name:10s} | {grade:6s} | {count}")
            
            # 显示重复班级的详细信息
            cursor.execute('SELECT id, class_name, grade FROM classes WHERE class_name = ? AND grade = ?', (class_name, grade))
            duplicates = cursor.fetchall()
            for dup_id, dup_name, dup_grade in duplicates:
                print(f"       -> ID: {dup_id}")
    else:
        print("✅ 没有发现重复的班级名称")
    
    conn.close()

if __name__ == "__main__":
    check_student_overlap()