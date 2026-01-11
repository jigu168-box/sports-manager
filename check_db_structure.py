#!/usr/bin/env python3
"""
检查数据库结构
"""

import sqlite3

def check_db_structure():
    """检查数据库结构"""
    print("🔧 检查数据库结构...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📊 数据库中的表 ({len(tables)}个):")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查students表结构
        print(f"\n📋 students表结构:")
        cursor.execute("PRAGMA table_info(students)")
        students_columns = cursor.fetchall()
        for col in students_columns:
            print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'}")
        
        # 检查classes表结构
        print(f"\n📋 classes表结构:")
        cursor.execute("PRAGMA table_info(classes)")
        classes_columns = cursor.fetchall()
        for col in classes_columns:
            print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'}")
        
        # 检查学生数据样本
        print(f"\n📋 学生数据样本:")
        cursor.execute("SELECT id, student_no, real_name, gender FROM students LIMIT 3")
        students = cursor.fetchall()
        for student in students:
            print(f"  ID:{student[0]} 学号:{student[1]} 姓名:{student[2]} 性别:{student[3]}")
        
        # 检查班级数据样本
        print(f"\n📋 班级数据样本:")
        cursor.execute("SELECT id, class_name, class_code, grade FROM classes LIMIT 3")
        classes = cursor.fetchall()
        for cls in classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 编码:{cls[2]} 年级:{cls[3]}")
        
        # 检查是否有班级关联表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%class%'")
        class_tables = cursor.fetchall()
        print(f"\n📋 班级相关表:")
        for table in class_tables:
            print(f"  - {table[0]}")
            
    except Exception as e:
        print(f"❌ 检查过程出错: {str(e)}")
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 数据库结构检查完成")

if __name__ == "__main__":
    check_db_structure()