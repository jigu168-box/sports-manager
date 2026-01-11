#!/usr/bin/env python3
"""
调试班级名称不统一和民族代码显示问题
"""

import sqlite3
import sys
sys.path.append('backend')

def debug_issues():
    """调试班级名称和民族代码问题"""
    
    print("=" * 80)
    print("调试班级名称不统一和民族代码显示问题")
    print("=" * 80)
    
    db_path = "backend/sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # ===== 第一部分：检查班级名称不统一问题 =====
        print("\n【第一部分：班级名称不统一问题】")
        print("-" * 40)
        
        cursor.execute("""
            SELECT class_code, class_name, grade_code, grade
            FROM classes 
            ORDER BY grade_code, class_code
        """)
        classes = cursor.fetchall()
        
        print("所有班级信息:")
        for class_code, class_name, grade_code, grade in classes:
            print(f"  {class_code}: {class_name} (年级编码:{grade_code}, 年级名称:{grade})")
        
        # 分析命名规律
        print(f"\n命名规律分析:")
        grade_11_classes = [c for c in classes if c[2] == '11']
        grade_12_classes = [c for c in classes if c[2] == '12']
        
        print(f"年级11的班级命名:")
        for class_code, class_name, grade_code, grade in grade_11_classes:
            print(f"  {class_code}: {class_name}")
        
        print(f"年级12的班级命名:")
        for class_code, class_name, grade_code, grade in grade_12_classes:
            print(f"  {class_code}: {class_name}")
        
        # ===== 第二部分：检查民族代码问题 =====
        print("\n【第二部分：民族代码显示问题】")
        print("-" * 40)
        
        cursor.execute("""
            SELECT ethnicity, COUNT(*) as count
            FROM students 
            GROUP BY ethnicity
            ORDER BY count DESC
        """)
        ethnicities = cursor.fetchall()
        
        print("学生民族分布:")
        for ethnicity, count in ethnicities:
            print(f"  {ethnicity}: {count}人")
        
        # 检查是否有数字编码
        numeric_ethnicities = [e for e in ethnicities if e[0].isdigit()]
        if numeric_ethnicities:
            print(f"\n发现数字编码的民族:")
            for ethnicity, count in numeric_ethnicities:
                print(f"  {ethnicity}: {count}人")
        
        # ===== 第三部分：检查年级统计问题 =====
        print("\n【第三部分：年级统计问题】")
        print("-" * 40)
        
        cursor.execute("""
            SELECT c.grade_code, c.grade, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code, c.grade
            ORDER BY c.grade_code
        """)
        grade_stats = cursor.fetchall()
        
        print("年级统计详情:")
        for grade_code, grade_name, student_count in grade_stats:
            print(f"  年级编码 {grade_code} ({grade_name}): {student_count}人")
        
        # 检查是否有学生数为0的年级
        zero_student_grades = [g for g in grade_stats if g[2] == 0]
        if zero_student_grades:
            print(f"\n发现学生数为0的年级:")
            for grade_code, grade_name, student_count in zero_student_grades:
                print(f"  年级编码 {grade_code} ({grade_name}): {student_count}人")
        
        # ===== 第四部分：检查具体的学生分配 =====
        print("\n【第四部分：学生分配详情】")
        print("-" * 40)
        
        cursor.execute("""
            SELECT c.grade_code, c.class_code, c.class_name, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.grade_code, c.class_code, c.class_name
            ORDER BY c.grade_code, c.class_code
        """)
        class_details = cursor.fetchall()
        
        print("各班级学生分配:")
        current_grade = None
        for grade_code, class_code, class_name, student_count in class_details:
            if grade_code != current_grade:
                print(f"\n  年级 {grade_code}:")
                current_grade = grade_code
            print(f"    {class_code} - {class_name}: {student_count}人")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    debug_issues()