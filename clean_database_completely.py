#!/usr/bin/env python3
"""
彻底清理数据库
"""

import sys
import os
import sqlite3

def clean_database_completely():
    """彻底清理数据库"""
    print("=" * 60)
    print("彻底清理数据库")
    print("=" * 60)
    
    db_path = "backend/sports_teaching.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查所有表的数据
        print("1. 检查所有表的数据")
        print("-" * 40)
        
        # 检查students表
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        print(f"Students表记录数: {student_count}")
        
        if student_count > 0:
            cursor.execute("SELECT id, real_name, student_no FROM students")
            students = cursor.fetchall()
            for student in students:
                print(f"  - ID: {student[0]}, 姓名: {student[1]}, 学籍号: {student[2]}")
        
        # 检查classes表
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        print(f"\nClasses表记录数: {class_count}")
        
        if class_count > 0:
            cursor.execute("SELECT id, class_name, class_code FROM classes")
            classes = cursor.fetchall()
            for cls in classes:
                print(f"  - ID: {cls[0]}, 班级名称: {cls[1]}, 班级编号: {cls[2]}")
        
        # 检查student_class_relations表
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count = cursor.fetchone()[0]
        print(f"\nStudent_class_relations表记录数: {relation_count}")
        
        if relation_count > 0:
            cursor.execute("SELECT id, student_id, class_id, is_current FROM student_class_relations")
            relations = cursor.fetchall()
            for relation in relations:
                print(f"  - ID: {relation[0]}, 学生ID: {relation[1]}, 班级ID: {relation[2]}, 当前: {relation[3]}")
        
        # 2. 检查特定的班级编号
        print(f"\n2. 检查特定的班级编号")
        print("-" * 40)
        
        target_class_codes = ["11011", "22011"]
        
        for class_code in target_class_codes:
            cursor.execute("SELECT id, class_name, class_code FROM classes WHERE class_code = ?", (class_code,))
            existing_class = cursor.fetchone()
            
            if existing_class:
                print(f"班级编号 {class_code} 已存在:")
                print(f"  - ID: {existing_class[0]}, 班级名称: {existing_class[1]}")
            else:
                print(f"班级编号 {class_code} 不存在")
        
        # 3. 清理所有数据
        print(f"\n3. 清理所有数据")
        print("-" * 40)
        
        # 删除所有关联
        cursor.execute("DELETE FROM student_class_relations")
        deleted_relations = cursor.rowcount
        print(f"删除了 {deleted_relations} 个学生-班级关联")
        
        # 删除所有班级
        cursor.execute("DELETE FROM classes")
        deleted_classes = cursor.rowcount
        print(f"删除了 {deleted_classes} 个班级")
        
        # 删除所有学生
        cursor.execute("DELETE FROM students")
        deleted_students = cursor.rowcount
        print(f"删除了 {deleted_students} 个学生")
        
        # 重置自增ID
        cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')")
        print("✅ 重置了自增ID")
        
        # 提交更改
        conn.commit()
        print("✅ 数据清理完成并已提交")
        
        # 4. 验证清理结果
        print(f"\n4. 验证清理结果")
        print("-" * 40)
        
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count_after = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count_after = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count_after = cursor.fetchone()[0]
        
        print(f"清理后 - 学生: {student_count_after}, 班级: {class_count_after}, 关联: {relation_count_after}")
        
        if student_count_after == 0 and class_count_after == 0 and relation_count_after == 0:
            print("✅ 数据库已完全清空")
        else:
            print("⚠️  数据库未完全清空")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库清理失败: {e}")
        import traceback
        traceback.print_exc()
        try:
            conn.rollback()
            conn.close()
        except:
            pass
        return False

if __name__ == "__main__":
    success = clean_database_completely()
    if success:
        print(f"\n🎉 数据库清理成功")
    else:
        print(f"\n❌ 数据库清理失败")