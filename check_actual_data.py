#!/usr/bin/env python3
"""
检查实际数据情况
"""

import sqlite3

def check_actual_data():
    """检查实际数据"""
    print("🔧 检查实际数据情况...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 检查所有表的记录数
        tables = ['students', 'classes', 'student_class_relations', 'users']
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"📊 {table}: {count} 条记录")
        
        # 检查students表的实际数据
        print(f"\n📋 students表前5条记录:")
        cursor.execute("SELECT id, student_no, real_name, gender, status FROM students LIMIT 5")
        students = cursor.fetchall()
        for student in students:
            print(f"  ID:{student[0]} 学号:{student[1]} 姓名:{student[2]} 性别:{student[3]} 状态:{student[4]}")
        
        # 检查classes表的实际数据
        print(f"\n📋 classes表前5条记录:")
        cursor.execute("SELECT id, class_name, class_code, grade, current_student_count FROM classes LIMIT 5")
        classes = cursor.fetchall()
        for cls in classes:
            print(f"  ID:{cls[0]} 名称:{cls[1]} 编码:{cls[2]} 年级:{cls[3]} 学生数:{cls[4]}")
        
        # 检查关联关系
        print(f"\n📋 学生班级关联情况:")
        cursor.execute("""
            SELECT s.real_name, c.class_name, scr.academic_year, scr.is_current
            FROM student_class_relations scr
            JOIN students s ON scr.student_id = s.id
            JOIN classes c ON scr.class_id = c.id
            WHERE scr.is_current = 1
            LIMIT 5
        """)
        relations = cursor.fetchall()
        for rel in relations:
            print(f"  学生:{rel[0]} -> 班级:{rel[1]} ({rel[2]}) 当前:{rel[3]}")
        
        # 检查没有关联的学生
        cursor.execute("""
            SELECT COUNT(*)
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        unassigned_count = cursor.fetchone()[0]
        print(f"\n📊 未分配班级的学生: {unassigned_count} 人")
        
    except Exception as e:
        print(f"❌ 检查过程出错: {str(e)}")
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 数据检查完成")

if __name__ == "__main__":
    check_actual_data()