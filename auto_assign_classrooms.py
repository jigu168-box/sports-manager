#!/usr/bin/env python3
"""
批量为班级分配教室
"""

import sqlite3
from datetime import datetime

def auto_assign_classrooms():
    """自动为未分配教室的班级分配教室"""
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 获取未分配教室的班级
        cursor.execute("""
            SELECT id, class_code, grade_code, class_name
            FROM classes 
            WHERE status = 'active' AND (classroom IS NULL OR classroom = '')
            ORDER BY grade_code, class_code
        """)
        
        unassigned_classes = cursor.fetchall()
        
        if not unassigned_classes:
            print("所有班级都已分配教室")
            return
        
        print(f"为 {len(unassigned_classes)} 个班级自动分配教室...")
        
        updated_count = 0
        for class_id, class_code, grade_code, class_name in unassigned_classes:
            # 根据年级编码生成教室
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
            
            # 生成教室号（使用班级编码的最后两位）
            room_suffix = class_code[-2:] if len(class_code) >= 2 else "01"
            classroom = f"{building}{floor}{room_suffix}"
            
            # 更新数据库
            cursor.execute("""
                UPDATE classes 
                SET classroom = ?, updated_at = ?
                WHERE id = ?
            """, (classroom, datetime.now().isoformat(), class_id))
            
            print(f"  {class_name} -> {classroom}")
            updated_count += 1
        
        conn.commit()
        conn.close()
        
        print(f"✓ 成功为 {updated_count} 个班级分配了教室")
        
    except Exception as e:
        print(f"✗ 自动分配失败: {e}")

if __name__ == "__main__":
    auto_assign_classrooms()
