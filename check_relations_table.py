#!/usr/bin/env python3
"""
检查学生班级关系表结构
"""

import sqlite3

def check_relations_table():
    """检查学生班级关系表"""
    print("🔧 检查学生班级关系表...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 检查student_class_relations表结构
        print(f"📋 student_class_relations表结构:")
        cursor.execute("PRAGMA table_info(student_class_relations)")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'}")
        
        # 检查数据样本
        print(f"\n📋 关系数据样本:")
        cursor.execute("SELECT * FROM student_class_relations LIMIT 5")
        relations = cursor.fetchall()
        for rel in relations:
            print(f"  {rel}")
        
        # 统计数据
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        total_relations = cursor.fetchone()[0]
        print(f"\n📊 总关系数: {total_relations}")
        
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        print(f"📊 总学生数: {total_students}")
        
        cursor.execute("SELECT COUNT(*) FROM classes")
        total_classes = cursor.fetchone()[0]
        print(f"📊 总班级数: {total_classes}")
        
    except Exception as e:
        print(f"❌ 检查过程出错: {str(e)}")
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 关系表检查完成")

if __name__ == "__main__":
    check_relations_table()