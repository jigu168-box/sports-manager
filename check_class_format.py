#!/usr/bin/env python3
"""
检查班级名称格式
"""

import sqlite3
import re

def check_class_format():
    """检查班级名称格式"""
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 检查有学生的班级信息
        cursor.execute('''
        SELECT c.id, c.class_name, c.grade, COUNT(scr.student_id) as student_count
        FROM classes c 
        LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
        GROUP BY c.id, c.class_name, c.grade
        HAVING student_count > 0
        ORDER BY student_count DESC
        LIMIT 10
        ''')
        class_info = cursor.fetchall()
        print('有学生的班级信息:')
        for info in class_info:
            print(f'  ID: {info[0]}, 班级: {info[1]}, 年级: {info[2]}, 学生数: {info[3]}')
        
        print()
        
        # 检查所有班级名称格式
        cursor.execute('SELECT DISTINCT class_name, grade FROM classes ORDER BY class_name LIMIT 20')
        all_classes = cursor.fetchall()
        print('所有班级名称格式分析:')
        
        numeric_classes = []
        campus_classes = []
        other_classes = []
        
        for cls in all_classes:
            class_name = cls[0]
            grade = cls[1]
            
            if re.match(r'^\d+$', class_name):
                numeric_classes.append((class_name, grade))
            elif '校区' in class_name or '班' in class_name:
                campus_classes.append((class_name, grade))
            else:
                other_classes.append((class_name, grade))
        
        print(f'数字编码格式班级 ({len(numeric_classes)}个):')
        for cls in numeric_classes[:10]:
            print(f'  {cls[0]} ({cls[1]})')
        
        print(f'\n校区格式班级 ({len(campus_classes)}个):')
        for cls in campus_classes:
            print(f'  {cls[0]} ({cls[1]})')
        
        print(f'\n其他格式班级 ({len(other_classes)}个):')
        for cls in other_classes:
            print(f'  {cls[0]} ({cls[1]})')
        
        # 分析数字编码的规律
        if numeric_classes:
            print('\n数字编码分析:')
            for code, grade in numeric_classes[:5]:
                if len(code) == 5:
                    grade_code = code[:2]
                    school_code = code[2:4]
                    class_code = code[4:]
                    print(f'  {code} -> 年级码:{grade_code}, 校区码:{school_code}, 班级码:{class_code} ({grade})')
        
    finally:
        conn.close()

if __name__ == "__main__":
    check_class_format()