#!/usr/bin/env python3
"""
修复学生班级关联问题
"""

import sqlite3
import random

def fix_class_relations():
    """修复学生班级关联"""
    print("🔧 修复学生班级关联...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 检查现有的班级ID
        cursor.execute("SELECT id, class_name FROM classes")
        valid_classes = cursor.fetchall()
        valid_class_ids = [cls[0] for cls in valid_classes]
        
        print(f"有效的班级ID: {valid_class_ids}")
        
        # 检查关联表中的无效班级ID
        cursor.execute("""
            SELECT DISTINCT class_id 
            FROM student_class_relations 
            WHERE class_id NOT IN ({})
        """.format(','.join(map(str, valid_class_ids))))
        invalid_class_ids = cursor.fetchall()
        
        print(f"无效的班级ID: {[cls[0] for cls in invalid_class_ids]}")
        
        # 修复无效的关联
        for invalid_id in invalid_class_ids:
            invalid_class_id = invalid_id[0]
            
            # 随机选择一个有效的班级ID
            new_class_id = random.choice(valid_class_ids)
            
            # 更新关联记录
            cursor.execute("""
                UPDATE student_class_relations 
                SET class_id = ? 
                WHERE class_id = ?
            """, (new_class_id, invalid_class_id))
            
            affected_rows = cursor.rowcount
            print(f"  将班级ID {invalid_class_id} 更新为 {new_class_id}，影响 {affected_rows} 条记录")
        
        # 提交更改
        conn.commit()
        
        # 验证修复结果
        print(f"\n📊 修复后的统计:")
        cursor.execute("""
            SELECT c.class_name, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.class_name
        """)
        class_stats = cursor.fetchall()
        
        for stat in class_stats:
            print(f"  班级 {stat[0]}: {stat[1]} 个学生")
        
        # 更新班级的学生数量
        print(f"\n🔄 更新班级学生数量...")
        for class_id in valid_class_ids:
            cursor.execute("""
                UPDATE classes 
                SET current_student_count = (
                    SELECT COUNT(*) 
                    FROM student_class_relations 
                    WHERE class_id = ? AND is_current = 1
                )
                WHERE id = ?
            """, (class_id, class_id))
        
        conn.commit()
        
        print("✅ 学生班级关联修复完成！")
        
    except Exception as e:
        print(f"❌ 修复过程出错: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 关联修复结束")

if __name__ == "__main__":
    fix_class_relations()