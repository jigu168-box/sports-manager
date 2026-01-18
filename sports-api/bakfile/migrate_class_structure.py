#!/usr/bin/env python3
"""
数据库结构迁移脚本
将现有的班级表结构迁移到新的字段结构
"""

import sqlite3
import sys
from pathlib import Path
from utils.grade_utils import get_grade_name_by_code, parse_class_code

def migrate_database(db_path: str):
    """迁移数据库结构"""
    print(f"开始迁移数据库: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. 检查当前表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"当前classes表字段: {column_names}")
        
        # 2. 检查是否需要添加新字段
        if 'grade_code' not in column_names:
            print("添加 grade_code 字段...")
            cursor.execute("ALTER TABLE classes ADD COLUMN grade_code VARCHAR(2)")
        
        # 3. 更新现有数据
        print("更新现有班级数据...")
        cursor.execute("SELECT id, class_code, grade_level FROM classes")
        classes = cursor.fetchall()
        
        for class_id, class_code, grade_level in classes:
            if class_code and len(class_code) == 5:
                # 从班级编号解析信息
                parsed_info = parse_class_code(class_code)
                grade_code = parsed_info['grade_code']
                grade_name = parsed_info['grade_name']
                class_name = parsed_info['class_name']
                
                # 更新记录
                cursor.execute("""
                    UPDATE classes 
                    SET grade_code = ?, grade = ?, class_name = ?
                    WHERE id = ?
                """, (grade_code, grade_name, class_name, class_id))
                
                print(f"更新班级 {class_id}: {class_code} -> {grade_name} {class_name}")
            else:
                # 处理没有班级编号的情况
                if grade_level:
                    # 根据grade_level生成grade_code
                    grade_code_map = {
                        1: '11', 2: '12', 3: '13', 4: '14', 5: '15', 6: '16',
                        7: '21', 8: '22', 9: '23', 10: '31', 11: '32', 12: '33'
                    }
                    grade_code = grade_code_map.get(grade_level, '11')
                    grade_name = get_grade_name_by_code(grade_code)
                    
                    cursor.execute("""
                        UPDATE classes 
                        SET grade_code = ?, grade = ?
                        WHERE id = ?
                    """, (grade_code, grade_name, class_id))
                    
                    print(f"更新班级 {class_id}: grade_level {grade_level} -> {grade_code} {grade_name}")
        
        # 4. 提交更改
        conn.commit()
        print("数据库迁移完成!")
        
        # 5. 验证迁移结果
        cursor.execute("SELECT id, class_code, grade_code, grade, class_name FROM classes LIMIT 5")
        sample_classes = cursor.fetchall()
        
        print("\n迁移后的样本数据:")
        print("ID | 班级编号 | 年级编号 | 年级名称 | 班级名称")
        print("-" * 60)
        for cls in sample_classes:
            print(f"{cls[0]:2d} | {cls[1] or 'None':8s} | {cls[2] or 'None':8s} | {cls[3] or 'None':8s} | {cls[4] or 'None'}")
        
    except Exception as e:
        conn.rollback()
        print(f"迁移失败: {e}")
        raise
    finally:
        conn.close()

def main():
    """主函数"""
    print("班级表结构迁移工具")
    print("=" * 50)
    
    # 迁移所有数据库文件
    db_files = [
        "sports_teaching.db",
        "sports-api/sports_teaching.db"
    ]
    
    for db_file in db_files:
        if Path(db_file).exists():
            try:
                migrate_database(db_file)
                print(f"✅ {db_file} 迁移成功")
            except Exception as e:
                print(f"❌ {db_file} 迁移失败: {e}")
        else:
            print(f"⚠️  {db_file} 文件不存在，跳过")
    
    print("\n" + "=" * 50)
    print("迁移完成!")

if __name__ == "__main__":
    main()