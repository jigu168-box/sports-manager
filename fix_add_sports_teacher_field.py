#!/usr/bin/env python3
"""
修复添加体育教师字段（SQLite兼容版本）
"""

import sqlite3
from datetime import datetime

def add_sports_teacher_field_sqlite():
    """为SQLite添加体育教师字段"""
    print("=== 添加体育教师字段（SQLite版本）===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查字段是否已存在
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        sports_teacher_exists = any(col[1] == 'sports_teacher_name' for col in columns)
        
        if sports_teacher_exists:
            print("✓ sports_teacher_name字段已存在")
            conn.close()
            return True
        
        # SQLite语法：添加字段（不支持COMMENT）
        cursor.execute("""
            ALTER TABLE classes 
            ADD COLUMN sports_teacher_name VARCHAR(100)
        """)
        
        conn.commit()
        print("✓ 成功添加sports_teacher_name字段")
        
        # 验证字段添加
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        sports_teacher_exists = any(col[1] == 'sports_teacher_name' for col in columns)
        if sports_teacher_exists:
            print("✓ 字段添加验证成功")
        else:
            print("✗ 字段添加验证失败")
            return False
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 添加字段失败: {e}")
        return False

def update_test_data_with_sports_teacher():
    """为测试数据添加体育教师"""
    print("\n=== 为测试数据添加体育教师 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 获取现有班级
        cursor.execute("""
            SELECT id, class_code, class_name
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        classes = cursor.fetchall()
        
        if not classes:
            print("没有找到活跃的班级")
            conn.close()
            return False
        
        # 为每个班级分配体育教师
        sports_teachers = ["张体育", "李体育", "王体育", "赵体育", "钱体育"]
        
        updated_count = 0
        for i, (class_id, class_code, class_name) in enumerate(classes):
            sports_teacher = sports_teachers[i % len(sports_teachers)]
            
            cursor.execute("""
                UPDATE classes 
                SET sports_teacher_name = ?, updated_at = ?
                WHERE id = ?
            """, (sports_teacher, datetime.now().isoformat(), class_id))
            
            if cursor.rowcount > 0:
                updated_count += 1
                print(f"  ✓ {class_name} -> {sports_teacher}")
        
        conn.commit()
        print(f"✓ 成功为 {updated_count} 个班级分配体育教师")
        
        # 显示更新结果
        cursor.execute("""
            SELECT class_code, class_name, class_teacher_name, 
                   assistant_teacher_name, sports_teacher_name
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        updated_classes = cursor.fetchall()
        print("\n更新后的教师分配:")
        print("班级编码 | 班级名称 | 班主任 | 副班主任 | 体育教师")
        print("-" * 70)
        
        for class_data in updated_classes:
            class_code, class_name, teacher, assistant, sports = class_data
            teacher_display = teacher or "未分配"
            assistant_display = assistant or "未分配"
            sports_display = sports or "未分配"
            print(f"{class_code} | {class_name:12s} | {teacher_display:8s} | {assistant_display:8s} | {sports_display}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 更新失败: {e}")
        return False

if __name__ == "__main__":
    # 1. 添加体育教师字段
    if add_sports_teacher_field_sqlite():
        # 2. 更新测试数据
        update_test_data_with_sports_teacher()
        
        print("\n✅ 数据库更新完成")
        print("下一步需要更新:")
        print("1. 后端模型 (models.py)")
        print("2. 后端API模式 (schemas.py)")
        print("3. 前端表格和表单 (ClassesV2.jsx)")
    else:
        print("\n❌ 数据库更新失败")