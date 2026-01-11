#!/usr/bin/env python3
"""
检查班级表结构
"""

import sqlite3

def check_classes_table_structure():
    """检查班级表结构"""
    
    print("=== 检查班级表结构 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("\n班级表字段:")
        for col in columns:
            col_id, name, data_type, not_null, default_val, pk = col
            null_info = "NOT NULL" if not_null else "NULL"
            default_info = f"DEFAULT {default_val}" if default_val else ""
            pk_info = "PRIMARY KEY" if pk else ""
            print(f"  {name} ({data_type}) {null_info} {default_info} {pk_info}")
        
        # 检查现有班级的字段值
        print(f"\n现有班级数据样本:")
        cursor.execute("""
            SELECT class_name, class_code, grade_code, start_date, end_date, 
                   class_teacher_id, max_student_count, current_student_count
            FROM classes 
            LIMIT 3
        """)
        samples = cursor.fetchall()
        
        for sample in samples:
            print(f"  班级: {sample[0]}")
            print(f"    编码: {sample[1]}, 年级: {sample[2]}")
            print(f"    开始日期: {sample[3]}, 结束日期: {sample[4]}")
            print(f"    班主任ID: {sample[5]}, 最大人数: {sample[6]}, 当前人数: {sample[7]}")
            print()
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    check_classes_table_structure()