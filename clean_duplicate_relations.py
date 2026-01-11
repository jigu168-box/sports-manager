#!/usr/bin/env python3
"""
清理重复的学生-班级关系
"""

import sqlite3

def clean_duplicate_relations():
    """清理重复的学生-班级关系"""
    
    print("=== 清理重复的学生-班级关系 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 统计清理前的数据
        cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
        before_count = cursor.fetchone()[0]
        print(f"\n清理前关系总数: {before_count}")
        
        # 2. 删除重复关系，保留最新的一条
        print("\n开始清理重复关系...")
        cursor.execute("""
            DELETE FROM student_class_relations 
            WHERE id NOT IN (
                SELECT MAX(id)
                FROM student_class_relations 
                WHERE is_current = 1
                GROUP BY student_id, class_id
            ) AND is_current = 1
        """)
        
        deleted_count = cursor.rowcount
        print(f"删除了 {deleted_count} 条重复关系")
        
        # 3. 处理学生多班级分配问题 - 保留最新的班级分配
        print("\n处理学生多班级分配...")
        cursor.execute("""
            DELETE FROM student_class_relations 
            WHERE id NOT IN (
                SELECT MAX(id)
                FROM student_class_relations 
                WHERE is_current = 1
                GROUP BY student_id
            ) AND is_current = 1
        """)
        
        multi_deleted = cursor.rowcount
        print(f"删除了 {multi_deleted} 条多班级分配关系")
        
        # 4. 统计清理后的数据
        cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
        after_count = cursor.fetchone()[0]
        print(f"\n清理后关系总数: {after_count}")
        
        # 5. 验证数据一致性
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) 
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        unassigned_count = cursor.fetchone()[0]
        
        assigned_count = after_count
        
        print(f"\n数据一致性验证:")
        print(f"  学生总数: {student_count}")
        print(f"  已分配学生: {assigned_count}")
        print(f"  未分配学生: {unassigned_count}")
        print(f"  总计: {assigned_count + unassigned_count}")
        
        if student_count == assigned_count + unassigned_count:
            print("  ✅ 数据一致性正常")
        else:
            print("  ⚠️  数据一致性仍有问题")
        
        # 6. 统计各年级分布
        print(f"\n清理后各年级分布:")
        cursor.execute("""
            SELECT c.grade_code, COUNT(DISTINCT c.id) as class_count, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        grade_stats = cursor.fetchall()
        
        for grade_code, class_count, student_count in grade_stats:
            print(f"    年级 {grade_code}: {class_count} 个班级, {student_count} 个学生")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ 数据清理完成")
        
    except Exception as e:
        print(f"❌ 清理失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    clean_duplicate_relations()