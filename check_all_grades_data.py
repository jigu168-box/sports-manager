#!/usr/bin/env python3
"""
检查数据库中所有年级的数据分布
"""

import sqlite3

def check_all_grades_data():
    """检查所有年级数据"""
    
    print("=== 检查数据库中所有年级数据 ===")
    
    db_path = "sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查所有班级的年级分布
        print("\n1. 班级表中的年级分布:")
        cursor.execute("""
            SELECT grade_code, grade, COUNT(*) as class_count
            FROM classes 
            GROUP BY grade_code, grade
            ORDER BY grade_code
        """)
        class_grades = cursor.fetchall()
        
        for grade_code, grade_name, count in class_grades:
            print(f"  年级编号 {grade_code} ({grade_name}): {count} 个班级")
        
        # 2. 检查每个年级的学生分配情况
        print("\n2. 各年级学生分配情况:")
        cursor.execute("""
            SELECT c.grade_code, c.grade, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code, c.grade
            ORDER BY c.grade_code
        """)
        student_distribution = cursor.fetchall()
        
        for grade_code, grade_name, student_count in student_distribution:
            print(f"  年级编号 {grade_code} ({grade_name}): {student_count} 个学生")
        
        # 3. 检查具体的班级和学生分配
        print("\n3. 详细班级和学生分配:")
        cursor.execute("""
            SELECT c.grade_code, c.class_code, c.class_name, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.grade_code, c.class_code, c.class_name
            ORDER BY c.grade_code, c.class_code
        """)
        class_details = cursor.fetchall()
        
        current_grade = None
        for grade_code, class_code, class_name, student_count in class_details:
            if grade_code != current_grade:
                print(f"\n  年级 {grade_code}:")
                current_grade = grade_code
            print(f"    {class_code} ({class_name}): {student_count} 个学生")
        
        # 4. 检查是否有未分配班级的学生
        print("\n4. 未分配班级的学生:")
        cursor.execute("""
            SELECT COUNT(*) 
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        unassigned_count = cursor.fetchone()[0]
        print(f"  未分配班级的学生: {unassigned_count} 人")
        
        # 5. 总结
        print(f"\n5. 数据总结:")
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM classes")
        total_classes = cursor.fetchone()[0]
        
        print(f"  总学生数: {total_students}")
        print(f"  总班级数: {total_classes}")
        print(f"  已分配学生: {total_students - unassigned_count}")
        print(f"  未分配学生: {unassigned_count}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    check_all_grades_data()