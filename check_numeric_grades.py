#!/usr/bin/env python3
"""
检查数据库中是否有数字格式的年级
"""

import sqlite3

def check_numeric_grades():
    """检查数字格式的年级"""
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 查询所有班级的年级数据
        cursor.execute('SELECT id, class_name, grade FROM classes ORDER BY id')
        classes = cursor.fetchall()
        
        print("=== 检查数字格式年级 ===")
        numeric_grades = []
        
        for cls in classes:
            class_id, class_name, grade = cls
            # 检查是否为纯数字或包含数字编码
            if grade and (grade.isdigit() or grade in ["11", "12", "13", "14", "15", "16", "21", "22", "23"]):
                numeric_grades.append(cls)
                print(f"ID: {class_id:2d} | 班级: {class_name:15s} | 年级: {grade}")
        
        if not numeric_grades:
            print("✅ 没有发现数字格式的年级")
        else:
            print(f"⚠️  发现 {len(numeric_grades)} 个班级使用数字格式年级")
        
        # 查看最近创建的班级
        print("\n=== 最近创建的班级 ===")
        cursor.execute('SELECT id, class_name, grade, created_at FROM classes ORDER BY created_at DESC LIMIT 10')
        recent_classes = cursor.fetchall()
        
        for cls in recent_classes:
            class_id, class_name, grade, created_at = cls
            print(f"ID: {class_id:2d} | 班级: {class_name:15s} | 年级: {grade:8s} | 创建时间: {created_at}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查失败: {str(e)}")

if __name__ == "__main__":
    check_numeric_grades()