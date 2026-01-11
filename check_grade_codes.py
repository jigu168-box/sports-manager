#!/usr/bin/env python3
"""
检查数据库中是否还有编码格式的年级
"""

import sqlite3

def check_grade_codes():
    """检查年级编码"""
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 查找所有班级的年级
    cursor.execute('SELECT id, class_name, grade FROM classes ORDER BY id')
    all_classes = cursor.fetchall()
    
    print("所有班级的年级数据:")
    print("ID | 班级名称 | 年级")
    print("-" * 30)
    
    code_format_classes = []
    for cls in all_classes:
        class_id, class_name, grade = cls
        print(f"{class_id:2d} | {class_name:10s} | {grade}")
        
        # 检查是否为编码格式
        if grade and (grade.isdigit() or grade in ["11", "12", "13", "14", "15", "16", "21", "22", "23", "31", "32", "33"]):
            code_format_classes.append(cls)
    
    print(f"\n找到 {len(code_format_classes)} 个编码格式的年级:")
    for cls in code_format_classes:
        print(f"ID {cls[0]}: {cls[1]} - {cls[2]}")
    
    conn.close()
    return code_format_classes

if __name__ == "__main__":
    check_grade_codes()