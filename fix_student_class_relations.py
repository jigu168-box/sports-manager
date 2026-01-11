#!/usr/bin/env python3
"""
修复学生班级关联数据的一致性问题
确保每个学生只有一个当前有效的班级关联
"""

import sqlite3
from datetime import datetime

def fix_duplicate_relations():
    """修复重复的班级关联"""
    print("=== 修复学生班级关联数据 ===")
    
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 1. 查找有多个当前班级的学生
        cursor.execute("""
        SELECT student_id, COUNT(*) as count
        FROM student_class_relations 
        WHERE is_current = 1
        GROUP BY student_id
        HAVING COUNT(*) > 1
        ORDER BY count DESC
        """)
        
        duplicate_students = cursor.fetchall()
        
        print(f"发现 {len(duplicate_students)} 个学生有多个当前班级关联")
        
        for student_id, count in duplicate_students[:10]:  # 只显示前10个
            # 获取学生姓名
            cursor.execute("SELECT real_name FROM students WHERE id = ?", (student_id,))
            student_name = cursor.fetchone()
            student_name = student_name[0] if student_name else f"学生ID{student_id}"
            
            print(f"学生 {student_name} (ID: {student_id}): {count} 个当前班级")
            
            # 获取该学生的所有当前关联
            cursor.execute("""
            SELECT id, class_id, academic_year, created_at
            FROM student_class_relations 
            WHERE student_id = ? AND is_current = 1
            ORDER BY created_at DESC
            """, (student_id,))
            
            relations = cursor.fetchall()
            
            if relations:
                # 保留最新的一个关联，其他的设为非当前
                keep_relation_id = relations[0][0]  # 最新的关联ID
                
                for i, (relation_id, class_id, academic_year, created_at) in enumerate(relations):
                    if i == 0:
                        print(f"  保留: 关联ID {relation_id} -> 班级ID {class_id} (最新)")
                    else:
                        print(f"  移除: 关联ID {relation_id} -> 班级ID {class_id}")
                        # 将旧的关联设为非当前
                        cursor.execute("""
                        UPDATE student_class_relations 
                        SET is_current = 0 
                        WHERE id = ?
                        """, (relation_id,))
        
        # 2. 特殊处理陈一凡的情况
        print(f"\n=== 特殊处理陈一凡的班级分配 ===")
        
        # 查找陈一凡
        cursor.execute("SELECT id FROM students WHERE real_name = '陈一凡'")
        chenyfan_result = cursor.fetchone()
        
        if chenyfan_result:
            chenyfan_id = chenyfan_result[0]
            
            # 将陈一凡的所有关联都设为非当前
            cursor.execute("""
            UPDATE student_class_relations 
            SET is_current = 0 
            WHERE student_id = ?
            """, (chenyfan_id,))
            
            # 重新分配陈一凡到班级编号11011（班级ID 1）
            cursor.execute("""
            INSERT INTO student_class_relations 
            (student_id, class_id, academic_year, status, join_date, is_current, created_at)
            VALUES (?, 1, '2024-2025', 'active', date('now'), 1, datetime('now'))
            """, (chenyfan_id,))
            
            print(f"✅ 重新分配陈一凡到班级编号11011（主校区1班）")
        
        # 3. 提交更改
        conn.commit()
        print(f"\n✅ 数据修复完成")
        
        # 4. 验证修复结果
        cursor.execute("""
        SELECT student_id, COUNT(*) as count
        FROM student_class_relations 
        WHERE is_current = 1
        GROUP BY student_id
        HAVING COUNT(*) > 1
        """)
        
        remaining_duplicates = cursor.fetchall()
        
        if remaining_duplicates:
            print(f"⚠️  仍有 {len(remaining_duplicates)} 个学生有多个当前班级")
        else:
            print(f"✅ 所有学生都只有一个当前班级关联")
        
        # 5. 验证陈一凡的分配
        cursor.execute("""
        SELECT c.class_code, c.class_name, c.grade
        FROM student_class_relations scr
        JOIN classes c ON scr.class_id = c.id
        WHERE scr.student_id = ? AND scr.is_current = 1
        """, (chenyfan_id,))
        
        chenyfan_class = cursor.fetchone()
        
        if chenyfan_class:
            class_code, class_name, grade = chenyfan_class
            print(f"✅ 陈一凡当前班级: {class_name} (编号: {class_code}, 年级: {grade})")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ 修复失败: {e}")
        raise
    finally:
        conn.close()

def main():
    """主函数"""
    print("学生班级关联数据修复工具")
    print("=" * 50)
    
    fix_duplicate_relations()
    
    print("\n" + "=" * 50)
    print("修复完成！")

if __name__ == "__main__":
    main()