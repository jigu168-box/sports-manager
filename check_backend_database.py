#!/usr/bin/env python3
"""
检查后端数据库中的学生和年级数据
"""

import sqlite3

def check_backend_database():
    """检查后端数据库"""
    
    print("=== 检查后端数据库中的学生和年级数据 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查学生总数
        print("\n1. 学生数据概况:")
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        print(f"  总学生数: {total_students}")
        
        # 2. 检查班级数据
        print("\n2. 班级数据概况:")
        cursor.execute("SELECT COUNT(*) FROM classes")
        total_classes = cursor.fetchone()[0]
        print(f"  总班级数: {total_classes}")
        
        # 3. 检查班级年级分布
        print("\n3. 班级年级分布:")
        cursor.execute("""
            SELECT grade_code, grade, COUNT(*) as class_count
            FROM classes 
            GROUP BY grade_code, grade
            ORDER BY grade_code
        """)
        class_grades = cursor.fetchall()
        
        for grade_code, grade_name, count in class_grades:
            print(f"  年级编号 {grade_code} ({grade_name}): {count} 个班级")
        
        # 4. 检查学生-班级关系
        print("\n4. 学生-班级关系:")
        cursor.execute("""
            SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1
        """)
        current_relations = cursor.fetchone()[0]
        print(f"  当前有效关系: {current_relations}")
        
        # 5. 检查各年级学生分配
        print("\n5. 各年级学生分配:")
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
        
        # 6. 检查具体班级分配
        print("\n6. 具体班级学生分配:")
        cursor.execute("""
            SELECT c.grade_code, c.class_code, c.class_name, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.grade_code, c.class_code, c.class_name
            HAVING student_count > 0
            ORDER BY c.grade_code, c.class_code
        """)
        class_details = cursor.fetchall()
        
        if class_details:
            current_grade = None
            for grade_code, class_code, class_name, student_count in class_details:
                if grade_code != current_grade:
                    print(f"\n  年级 {grade_code}:")
                    current_grade = grade_code
                print(f"    {class_code} ({class_name}): {student_count} 个学生")
        else:
            print("  没有找到有学生的班级")
        
        # 7. 检查学生样本数据
        print("\n7. 学生样本数据 (前5个):")
        cursor.execute("""
            SELECT s.id, s.real_name, c.grade_code, c.class_code, c.class_name
            FROM students s
            JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            JOIN classes c ON scr.class_id = c.id
            LIMIT 5
        """)
        student_samples = cursor.fetchall()
        
        for student_id, name, grade_code, class_code, class_name in student_samples:
            print(f"  ID: {student_id}, 姓名: {name}, 年级: {grade_code}, 班级: {class_code} ({class_name})")
        
        # 8. 检查是否所有学生都在同一年级
        print("\n8. 年级分布分析:")
        cursor.execute("""
            SELECT c.grade_code, COUNT(scr.student_id) as count
            FROM student_class_relations scr
            JOIN classes c ON scr.class_id = c.id
            WHERE scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        grade_distribution = cursor.fetchall()
        
        if len(grade_distribution) == 1:
            grade_code, count = grade_distribution[0]
            print(f"  ⚠️  所有 {count} 个学生都在年级 {grade_code}")
        else:
            print(f"  学生分布在 {len(grade_distribution)} 个年级:")
            for grade_code, count in grade_distribution:
                print(f"    年级 {grade_code}: {count} 个学生")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    check_backend_database()