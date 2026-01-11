#!/usr/bin/env python3
"""
调试年级编号识别问题
检查学生数据中的年级编号字段和班级关联
"""

import sqlite3
import json

def debug_grade_code_issue():
    """调试年级编号显示问题"""
    
    print("=== 调试年级编号识别问题 ===")
    
    # 连接数据库
    db_path = "sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查学生表结构
        print("\n1. 学生表结构:")
        cursor.execute("PRAGMA table_info(students)")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # 2. 检查班级表结构
        print("\n2. 班级表结构:")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # 3. 检查学生数据样本
        print("\n3. 学生数据样本 (前5条):")
        cursor.execute("""
            SELECT id, real_name, grade_code, class_code, class_name 
            FROM students 
            LIMIT 5
        """)
        students = cursor.fetchall()
        for student in students:
            print(f"  ID: {student[0]}, 姓名: {student[1]}, 年级编号: {student[2]}, 班级编号: {student[3]}, 班级名称: {student[4]}")
        
        # 4. 检查班级数据样本
        print("\n4. 班级数据样本:")
        cursor.execute("""
            SELECT id, class_name, class_code, grade_code 
            FROM classes 
            LIMIT 10
        """)
        classes = cursor.fetchall()
        for cls in classes:
            print(f"  ID: {cls[0]}, 班级名称: {cls[1]}, 班级编号: {cls[2]}, 年级编号: {cls[3]}")
        
        # 5. 检查年级编号分布
        print("\n5. 学生表中年级编号分布:")
        cursor.execute("""
            SELECT grade_code, COUNT(*) as count 
            FROM students 
            WHERE grade_code IS NOT NULL 
            GROUP BY grade_code 
            ORDER BY grade_code
        """)
        grade_dist = cursor.fetchall()
        for grade, count in grade_dist:
            print(f"  年级 {grade}: {count} 人")
        
        # 6. 检查班级表中年级编号分布
        print("\n6. 班级表中年级编号分布:")
        cursor.execute("""
            SELECT grade_code, COUNT(*) as count 
            FROM classes 
            WHERE grade_code IS NOT NULL 
            GROUP BY grade_code 
            ORDER BY grade_code
        """)
        class_grade_dist = cursor.fetchall()
        for grade, count in class_grade_dist:
            print(f"  年级 {grade}: {count} 个班级")
        
        # 7. 检查学生-班级关联
        print("\n7. 学生-班级关联检查:")
        cursor.execute("""
            SELECT s.real_name, s.grade_code as student_grade, s.class_code, 
                   c.grade_code as class_grade, c.class_name
            FROM students s
            LEFT JOIN classes c ON s.class_code = c.class_code
            WHERE s.grade_code != c.grade_code OR s.grade_code IS NULL OR c.grade_code IS NULL
            LIMIT 10
        """)
        mismatches = cursor.fetchall()
        if mismatches:
            print("  发现年级编号不匹配的记录:")
            for mismatch in mismatches:
                print(f"    学生: {mismatch[0]}, 学生年级: {mismatch[1]}, 班级编号: {mismatch[2]}, 班级年级: {mismatch[3]}, 班级名称: {mismatch[4]}")
        else:
            print("  所有学生-班级年级编号匹配正常")
        
        # 8. 检查班级编号格式
        print("\n8. 班级编号格式分析:")
        cursor.execute("""
            SELECT DISTINCT class_code, LENGTH(class_code) as code_length
            FROM classes 
            WHERE class_code IS NOT NULL
            ORDER BY class_code
        """)
        class_codes = cursor.fetchall()
        for code, length in class_codes[:10]:  # 只显示前10个
            print(f"  班级编号: {code}, 长度: {length}")
            if length == 5:
                grade_part = code[:2] if len(code) >= 2 else ''
                campus_part = code[2:4] if len(code) >= 4 else ''
                class_part = code[4:] if len(code) >= 5 else ''
                print(f"    -> 年级部分: {grade_part}, 校区部分: {campus_part}, 班级部分: {class_part}")
        
        # 9. 检查是否存在student_class_relations表
        print("\n9. 检查学生-班级关系表:")
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='student_class_relations'
        """)
        relation_table = cursor.fetchone()
        if relation_table:
            print("  找到student_class_relations表")
            cursor.execute("""
                SELECT s.real_name, s.grade_code as direct_grade, 
                       c.grade_code as class_grade, c.class_name
                FROM students s
                JOIN student_class_relations scr ON s.id = scr.student_id
                JOIN classes c ON scr.class_id = c.id
                LIMIT 5
            """)
            relations = cursor.fetchall()
            for rel in relations:
                print(f"    学生: {rel[0]}, 直接年级: {rel[1]}, 班级年级: {rel[2]}, 班级: {rel[3]}")
        else:
            print("  未找到student_class_relations表")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    debug_grade_code_issue()