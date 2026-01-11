#!/usr/bin/env python3
"""
调试学生年级编号映射问题
检查学生数据的实际结构和年级信息来源
"""

import sqlite3
import json

def debug_student_grade_mapping():
    """调试学生年级编号映射"""
    
    print("=== 调试学生年级编号映射问题 ===")
    
    # 连接数据库
    db_path = "sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查学生表实际结构
        print("\n1. 学生表实际字段:")
        cursor.execute("PRAGMA table_info(students)")
        columns = cursor.fetchall()
        student_fields = []
        for col in columns:
            student_fields.append(col[1])
            print(f"  - {col[1]} ({col[2]})")
        
        # 2. 检查学生数据样本（不包含grade_code）
        print("\n2. 学生数据样本:")
        cursor.execute("""
            SELECT id, real_name, student_no, education_id
            FROM students 
            LIMIT 5
        """)
        students = cursor.fetchall()
        for student in students:
            print(f"  ID: {student[0]}, 姓名: {student[1]}, 学籍号: {student[2]}, 教育ID: {student[3]}")
        
        # 3. 检查班级数据
        print("\n3. 班级数据样本:")
        cursor.execute("""
            SELECT id, class_name, class_code, grade_code, grade
            FROM classes 
            LIMIT 10
        """)
        classes = cursor.fetchall()
        for cls in classes:
            print(f"  ID: {cls[0]}, 班级: {cls[1]}, 班级编号: {cls[2]}, 年级编号: {cls[3]}, 年级: {cls[4]}")
        
        # 4. 检查学生-班级关系表
        print("\n4. 学生-班级关系:")
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='student_class_relations'
        """)
        if cursor.fetchone():
            print("  找到student_class_relations表")
            cursor.execute("""
                SELECT s.id, s.real_name, c.class_name, c.class_code, c.grade_code, c.grade
                FROM students s
                JOIN student_class_relations scr ON s.id = scr.student_id
                JOIN classes c ON scr.class_id = c.id
                LIMIT 10
            """)
            relations = cursor.fetchall()
            print("  学生-班级关联数据:")
            for rel in relations:
                print(f"    学生ID: {rel[0]}, 姓名: {rel[1]}, 班级: {rel[2]}, 班级编号: {rel[3]}, 年级编号: {rel[4]}, 年级: {rel[5]}")
        else:
            print("  未找到student_class_relations表")
        
        # 5. 检查后端API返回的学生数据结构
        print("\n5. 模拟后端API查询:")
        cursor.execute("""
            SELECT s.*, c.class_name, c.class_code, c.grade_code, c.grade
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id
            LEFT JOIN classes c ON scr.class_id = c.id
            LIMIT 3
        """)
        api_data = cursor.fetchall()
        
        # 获取列名
        cursor.execute("PRAGMA table_info(students)")
        student_columns = [col[1] for col in cursor.fetchall()]
        
        print("  API返回数据结构模拟:")
        for row in api_data:
            student_data = dict(zip(student_columns, row[:len(student_columns)]))
            # 添加班级相关字段
            if len(row) > len(student_columns):
                student_data['class_name'] = row[len(student_columns)]
                student_data['class_code'] = row[len(student_columns) + 1]
                student_data['grade_code'] = row[len(student_columns) + 2]  # 这里应该来自班级表
                student_data['grade'] = row[len(student_columns) + 3]
            
            print(f"    学生: {student_data['real_name']}")
            print(f"      - grade_code: {student_data.get('grade_code', 'None')}")
            print(f"      - class_code: {student_data.get('class_code', 'None')}")
            print(f"      - class_name: {student_data.get('class_name', 'None')}")
        
        # 6. 检查年级编号的正确提取逻辑
        print("\n6. 年级编号提取逻辑验证:")
        cursor.execute("""
            SELECT DISTINCT class_code, grade_code
            FROM classes 
            WHERE class_code IS NOT NULL AND grade_code IS NOT NULL
            ORDER BY class_code
        """)
        class_grades = cursor.fetchall()
        
        print("  班级编号 -> 年级编号映射:")
        for class_code, grade_code in class_grades[:10]:
            print(f"    {class_code} -> {grade_code}")
            
            # 验证从班级编号提取年级编号的逻辑
            if len(class_code) == 5:
                extracted_grade = class_code[:2]
                matches = extracted_grade == grade_code
                print(f"      提取的年级: {extracted_grade}, 实际年级: {grade_code}, 匹配: {matches}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    debug_student_grade_mapping()