#!/usr/bin/env python3
"""
检查数据库唯一性约束
"""

import sys
import os
import sqlite3

def check_database_uniqueness():
    """检查数据库唯一性约束"""
    print("=" * 60)
    print("检查数据库唯一性约束")
    print("=" * 60)
    
    # 检查backend数据库
    db_path = "backend/sports_teaching.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查表结构和约束
        print("1. 检查表结构和约束")
        print("-" * 40)
        
        # 检查students表
        cursor.execute("PRAGMA table_info(students)")
        students_columns = cursor.fetchall()
        
        print("Students表结构:")
        for col in students_columns:
            print(f"  - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'} {'PRIMARY KEY' if col[5] else ''}")
        
        # 检查students表的索引
        cursor.execute("PRAGMA index_list(students)")
        students_indexes = cursor.fetchall()
        
        print("\nStudents表索引:")
        for idx in students_indexes:
            cursor.execute(f"PRAGMA index_info({idx[1]})")
            idx_info = cursor.fetchall()
            print(f"  - {idx[1]} ({'UNIQUE' if idx[2] else 'NON-UNIQUE'}): {[col[2] for col in idx_info]}")
        
        # 检查classes表
        cursor.execute("PRAGMA table_info(classes)")
        classes_columns = cursor.fetchall()
        
        print("\nClasses表结构:")
        for col in classes_columns:
            print(f"  - {col[1]} ({col[2]}) {'NOT NULL' if col[3] else 'NULL'} {'PRIMARY KEY' if col[5] else ''}")
        
        # 检查classes表的索引
        cursor.execute("PRAGMA index_list(classes)")
        classes_indexes = cursor.fetchall()
        
        print("\nClasses表索引:")
        for idx in classes_indexes:
            cursor.execute(f"PRAGMA index_info({idx[1]})")
            idx_info = cursor.fetchall()
            print(f"  - {idx[1]} ({'UNIQUE' if idx[2] else 'NON-UNIQUE'}): {[col[2] for col in idx_info]}")
        
        # 2. 检查数据重复情况
        print(f"\n2. 检查数据重复情况")
        print("-" * 40)
        
        # 检查学生学籍号重复
        cursor.execute("""
            SELECT student_no, COUNT(*) as count 
            FROM students 
            WHERE student_no IS NOT NULL 
            GROUP BY student_no 
            HAVING COUNT(*) > 1
        """)
        duplicate_students = cursor.fetchall()
        
        if duplicate_students:
            print("重复的学生学籍号:")
            for student_no, count in duplicate_students:
                print(f"  - {student_no}: {count} 个重复")
        else:
            print("✅ 学生学籍号无重复")
        
        # 检查班级编号重复
        cursor.execute("""
            SELECT class_code, COUNT(*) as count 
            FROM classes 
            WHERE class_code IS NOT NULL 
            GROUP BY class_code 
            HAVING COUNT(*) > 1
        """)
        duplicate_classes = cursor.fetchall()
        
        if duplicate_classes:
            print("重复的班级编号:")
            for class_code, count in duplicate_classes:
                print(f"  - {class_code}: {count} 个重复")
        else:
            print("✅ 班级编号无重复")
        
        # 3. 检查当前数据
        print(f"\n3. 检查当前数据")
        print("-" * 40)
        
        # 所有学生
        cursor.execute("SELECT id, real_name, student_no FROM students")
        students = cursor.fetchall()
        
        print(f"学生数据 ({len(students)} 个):")
        for student in students:
            print(f"  - ID: {student[0]}, 姓名: {student[1]}, 学籍号: {student[2]}")
        
        # 所有班级
        cursor.execute("SELECT id, class_name, class_code, grade_code FROM classes")
        classes = cursor.fetchall()
        
        print(f"\n班级数据 ({len(classes)} 个):")
        for cls in classes:
            print(f"  - ID: {cls[0]}, 班级名称: {cls[1]}, 班级编号: {cls[2]}, 年级编号: {cls[3]}")
        
        # 所有关联
        cursor.execute("SELECT id, student_id, class_id, is_current FROM student_class_relations")
        relations = cursor.fetchall()
        
        print(f"\n学生-班级关联 ({len(relations)} 个):")
        for relation in relations:
            print(f"  - ID: {relation[0]}, 学生ID: {relation[1]}, 班级ID: {relation[2]}, 当前: {relation[3]}")
        
        # 4. 检查外键约束
        print(f"\n4. 检查外键约束")
        print("-" * 40)
        
        cursor.execute("PRAGMA foreign_key_check")
        fk_violations = cursor.fetchall()
        
        if fk_violations:
            print("外键约束违反:")
            for violation in fk_violations:
                print(f"  - {violation}")
        else:
            print("✅ 外键约束正常")
        
        # 5. 测试插入操作
        print(f"\n5. 测试插入操作")
        print("-" * 40)
        
        # 测试插入学生
        try:
            cursor.execute("""
                INSERT INTO students (real_name, student_no, gender, ethnicity, enrollment_date, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("测试学生", "99999", "male", "汉族", "2024-01-01", "active"))
            
            student_id = cursor.lastrowid
            print(f"✅ 学生插入成功，ID: {student_id}")
            
            # 测试插入班级
            cursor.execute("""
                INSERT INTO classes (class_name, class_code, grade_code, grade, academic_year, status, max_student_count, current_student_count, start_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ("测试班级", "99999", "99", "测试年级", "2024", "active", 50, 0, "2024-09-01"))
            
            class_id = cursor.lastrowid
            print(f"✅ 班级插入成功，ID: {class_id}")
            
            # 测试插入关联
            cursor.execute("""
                INSERT INTO student_class_relations (student_id, class_id, academic_year, status, is_current)
                VALUES (?, ?, ?, ?, ?)
            """, (student_id, class_id, 2024, "active", 1))
            
            relation_id = cursor.lastrowid
            print(f"✅ 关联插入成功，ID: {relation_id}")
            
            # 回滚测试数据
            conn.rollback()
            print("✅ 测试数据已回滚")
            
        except Exception as e:
            print(f"❌ 插入测试失败: {e}")
            conn.rollback()
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_sqlalchemy_models():
    """检查SQLAlchemy模型定义"""
    print(f"\n" + "=" * 60)
    print("检查SQLAlchemy模型定义")
    print("=" * 60)
    
    try:
        sys.path.insert(0, 'backend')
        from models import Student, Class, StudentClassRelation
        from sqlalchemy import inspect
        
        # 检查Student模型
        print("Student模型:")
        student_mapper = inspect(Student)
        for column in student_mapper.columns:
            constraints = []
            if column.primary_key:
                constraints.append("PRIMARY KEY")
            if column.unique:
                constraints.append("UNIQUE")
            if not column.nullable:
                constraints.append("NOT NULL")
            
            constraint_str = f" ({', '.join(constraints)})" if constraints else ""
            print(f"  - {column.name}: {column.type}{constraint_str}")
        
        # 检查Class模型
        print("\nClass模型:")
        class_mapper = inspect(Class)
        for column in class_mapper.columns:
            constraints = []
            if column.primary_key:
                constraints.append("PRIMARY KEY")
            if column.unique:
                constraints.append("UNIQUE")
            if not column.nullable:
                constraints.append("NOT NULL")
            
            constraint_str = f" ({', '.join(constraints)})" if constraints else ""
            print(f"  - {column.name}: {column.type}{constraint_str}")
        
        # 检查StudentClassRelation模型
        print("\nStudentClassRelation模型:")
        relation_mapper = inspect(StudentClassRelation)
        for column in relation_mapper.columns:
            constraints = []
            if column.primary_key:
                constraints.append("PRIMARY KEY")
            if column.unique:
                constraints.append("UNIQUE")
            if not column.nullable:
                constraints.append("NOT NULL")
            
            constraint_str = f" ({', '.join(constraints)})" if constraints else ""
            print(f"  - {column.name}: {column.type}{constraint_str}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模型检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success1 = check_database_uniqueness()
    success2 = check_sqlalchemy_models()
    
    if success1 and success2:
        print(f"\n🎉 数据库唯一性检查完成")
    else:
        print(f"\n❌ 数据库唯一性检查失败")