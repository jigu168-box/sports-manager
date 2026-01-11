#!/usr/bin/env python3
"""
比较两个数据库的内容
"""

import sqlite3
import os

def check_database(db_path, name):
    """检查数据库内容"""
    print(f"\n{name} ({db_path}):")
    print("-" * 50)
    
    if not os.path.exists(db_path):
        print("❌ 数据库文件不存在")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查学生表
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        print(f"学生数量: {student_count}")
        
        if student_count > 0:
            cursor.execute("SELECT id, real_name, student_no FROM students LIMIT 5")
            students = cursor.fetchall()
            print("学生列表:")
            for student in students:
                print(f"  - ID: {student[0]}, 姓名: {student[1]}, 学籍号: {student[2]}")
        
        # 检查班级表
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        print(f"班级数量: {class_count}")
        
        if class_count > 0:
            cursor.execute("SELECT id, class_name, class_code FROM classes LIMIT 5")
            classes = cursor.fetchall()
            print("班级列表:")
            for cls in classes:
                print(f"  - ID: {cls[0]}, 班级名称: {cls[1]}, 班级编号: {cls[2]}")
        
        # 检查学生-班级关联表
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count = cursor.fetchone()[0]
        print(f"学生-班级关联数量: {relation_count}")
        
        if relation_count > 0:
            cursor.execute("""
                SELECT scr.student_id, scr.class_id, scr.is_current, s.real_name, c.class_name
                FROM student_class_relations scr
                LEFT JOIN students s ON scr.student_id = s.id
                LEFT JOIN classes c ON scr.class_id = c.id
                LIMIT 5
            """)
            relations = cursor.fetchall()
            print("学生-班级关联:")
            for relation in relations:
                print(f"  - 学生ID: {relation[0]}, 班级ID: {relation[1]}, 当前: {relation[2]}")
                print(f"    学生: {relation[3]}, 班级: {relation[4]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查数据库失败: {e}")

def main():
    """主函数"""
    print("=" * 60)
    print("数据库内容比较")
    print("=" * 60)
    
    # 检查根目录的数据库
    check_database("sports_teaching.db", "根目录数据库")
    
    # 检查backend目录的数据库
    check_database("backend/sports_teaching.db", "Backend目录数据库")

if __name__ == "__main__":
    main()