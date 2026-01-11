#!/usr/bin/env python3
"""
检查班级管理中教室字段的状态
"""

import sqlite3
import json
from datetime import datetime

def check_classroom_field():
    """检查教室字段的状态"""
    print("=== 班级教室字段状态检查 ===")
    
    try:
        # 连接数据库
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 1. 检查classes表结构
        print("\n1. 检查classes表结构...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        classroom_exists = False
        for column in columns:
            if column[1] == 'classroom':
                classroom_exists = True
                print(f"✓ 找到classroom字段: {column}")
                break
        
        if not classroom_exists:
            print("✗ classroom字段不存在")
            return False
        
        # 2. 检查现有班级的教室字段值
        print("\n2. 检查现有班级的教室字段值...")
        cursor.execute("""
            SELECT id, class_code, class_name, classroom, 
                   class_teacher_name, status, created_at
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        classes = cursor.fetchall()
        print(f"找到 {len(classes)} 个活跃班级")
        
        if classes:
            print("\n班级教室分配情况:")
            print("ID | 班级编码 | 班级名称 | 教室 | 班主任 | 状态")
            print("-" * 80)
            
            empty_classroom_count = 0
            for class_data in classes:
                class_id, class_code, class_name, classroom, teacher, status, created_at = class_data
                classroom_display = classroom if classroom else "未分配"
                teacher_display = teacher if teacher else "未分配"
                
                if not classroom:
                    empty_classroom_count += 1
                
                print(f"{class_id:2d} | {class_code:8s} | {class_name:12s} | {classroom_display:8s} | {teacher_display:8s} | {status}")
            
            print(f"\n统计:")
            print(f"  总班级数: {len(classes)}")
            print(f"  未分配教室: {empty_classroom_count}")
            print(f"  已分配教室: {len(classes) - empty_classroom_count}")
            
            if empty_classroom_count > 0:
                print(f"\n⚠️  有 {empty_classroom_count} 个班级的教室字段为空")
        else:
            print("没有找到活跃的班级")
        
        # 3. 检查前端显示逻辑
        print("\n3. 前端显示逻辑分析:")
        print("根据代码分析，前端在以下位置显示教室信息:")
        print("  - 表格列: 显示classroom字段，如果为空显示'未分配'")
        print("  - 编辑表单: 提供classroom输入框，允许手动填写")
        print("  - 详情页面: 显示classroom字段值")
        
        # 4. 建议的修复方案
        print("\n4. 修复建议:")
        if empty_classroom_count > 0:
            print("  方案1: 为现有班级手动分配教室")
            print("  方案2: 设置默认教室命名规则（如：教学楼A + 班级编码）")
            print("  方案3: 保持现状，允许用户手动填写")
        else:
            print("  ✓ 所有班级都已分配教室，无需修复")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        return False

def suggest_classroom_assignment():
    """建议教室分配方案"""
    print("\n=== 教室分配建议 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 获取未分配教室的班级
        cursor.execute("""
            SELECT id, class_code, class_name, grade_code
            FROM classes 
            WHERE status = 'active' AND (classroom IS NULL OR classroom = '')
            ORDER BY grade_code, class_code
        """)
        
        unassigned_classes = cursor.fetchall()
        
        if unassigned_classes:
            print(f"为 {len(unassigned_classes)} 个班级建议教室分配:")
            print("\n建议的教室分配方案:")
            print("班级ID | 班级编码 | 班级名称 | 建议教室")
            print("-" * 50)
            
            for i, (class_id, class_code, class_name, grade_code) in enumerate(unassigned_classes):
                # 根据年级编码生成教室建议
                if grade_code and grade_code.startswith('1'):  # 小学
                    building = "教学楼A"
                    floor = "1" if grade_code in ['11', '12'] else "2" if grade_code in ['13', '14'] else "3"
                elif grade_code and grade_code.startswith('2'):  # 初中
                    building = "教学楼B"
                    floor = "1" if grade_code == '21' else "2" if grade_code == '22' else "3"
                elif grade_code and grade_code.startswith('3'):  # 高中
                    building = "教学楼C"
                    floor = "1" if grade_code == '31' else "2" if grade_code == '32' else "3"
                else:
                    building = "教学楼A"
                    floor = "1"
                
                # 生成教室号
                room_number = f"{floor}{str(i % 10 + 1).zfill(2)}"
                suggested_classroom = f"{building}{room_number}"
                
                print(f"{class_id:6d} | {class_code:8s} | {class_name:12s} | {suggested_classroom}")
        else:
            print("✓ 所有班级都已分配教室")
        
        conn.close()
        
    except Exception as e:
        print(f"✗ 生成建议失败: {e}")

if __name__ == "__main__":
    success = check_classroom_field()
    if success:
        suggest_classroom_assignment()
        print("\n📋 总结:")
        print("1. 教室字段在数据库中存在且可以正常使用")
        print("2. 前端表单支持手动填写教室信息")
        print("3. 如果显示'未分配'，说明该字段为空值")
        print("4. 可以通过编辑班级功能手动设置教室")