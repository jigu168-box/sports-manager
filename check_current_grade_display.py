#!/usr/bin/env python3
"""
检查当前数据库中的年级显示问题
"""

import sqlite3
import sys
import os

def check_grade_display():
    """检查数据库中的年级显示"""
    print("=== 检查当前数据库中的年级显示 ===")
    
    try:
        # 连接数据库
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 查询班级表
        cursor.execute("SELECT id, class_name, grade, grade_level FROM classes LIMIT 10")
        classes = cursor.fetchall()
        
        print("当前班级数据:")
        print("ID | 班级名称 | 年级 | 年级级别")
        print("-" * 50)
        
        for cls in classes:
            class_id, class_name, grade, grade_level = cls
            print(f"{class_id:2d} | {class_name:8s} | {grade:6s} | {grade_level}")
            
            # 检查年级是否为编码格式
            if grade and grade.isdigit() and len(grade) == 2:
                print(f"   ⚠️  年级显示为编码格式: {grade}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查失败: {str(e)}")

def fix_existing_grade_display():
    """修复现有数据库中的年级显示"""
    print("\n=== 修复现有数据库中的年级显示 ===")
    
    # 年级编码映射
    grade_code_map = {
        "11": "一年级", "12": "二年级", "13": "三年级", 
        "14": "四年级", "15": "五年级", "16": "六年级",
        "21": "七年级", "22": "八年级", "23": "九年级",
        "31": "十年级", "32": "十一年级", "33": "十二年级"
    }
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 查找需要修复的班级
        cursor.execute("SELECT id, grade FROM classes WHERE grade IN ('11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33')")
        classes_to_fix = cursor.fetchall()
        
        print(f"找到 {len(classes_to_fix)} 个需要修复的班级")
        
        fixed_count = 0
        for class_id, grade in classes_to_fix:
            if grade in grade_code_map:
                new_grade = grade_code_map[grade]
                cursor.execute("UPDATE classes SET grade = ? WHERE id = ?", (new_grade, class_id))
                print(f"班级 {class_id}: {grade} -> {new_grade}")
                fixed_count += 1
        
        conn.commit()
        conn.close()
        
        print(f"✅ 成功修复了 {fixed_count} 个班级的年级显示")
        
    except Exception as e:
        print(f"❌ 修复失败: {str(e)}")

if __name__ == "__main__":
    check_grade_display()
    fix_existing_grade_display()
    print("\n再次检查修复结果:")
    check_grade_display()