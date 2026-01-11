#!/usr/bin/env python3
"""
修复数据问题：重复班级关联和重复班级
"""

import sqlite3

def fix_duplicate_student_relations():
    """修复重复的学生班级关联"""
    print("=== 修复重复的学生班级关联 ===")
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 查找重复关联的学生
    cursor.execute('''
        SELECT student_id, COUNT(*) as class_count 
        FROM student_class_relations 
        GROUP BY student_id 
        HAVING COUNT(*) > 1
    ''')
    
    overlapping_students = cursor.fetchall()
    
    for student_id, class_count in overlapping_students:
        print(f"处理学生 {student_id} 的 {class_count} 个班级关联")
        
        # 获取该学生的所有班级关联
        cursor.execute('''
            SELECT id, class_id, created_at 
            FROM student_class_relations 
            WHERE student_id = ?
            ORDER BY created_at DESC
        ''', (student_id,))
        
        relations = cursor.fetchall()
        
        if len(relations) > 1:
            # 保留最新的关联，删除其他的
            keep_relation = relations[0]  # 最新的
            delete_relations = relations[1:]  # 其他的
            
            print(f"  保留关联ID {keep_relation[0]} (班级ID: {keep_relation[1]})")
            
            for rel in delete_relations:
                cursor.execute('DELETE FROM student_class_relations WHERE id = ?', (rel[0],))
                print(f"  删除关联ID {rel[0]} (班级ID: {rel[1]})")
    
    conn.commit()
    print(f"✅ 修复了 {len(overlapping_students)} 个学生的重复班级关联")
    
    conn.close()

def fix_duplicate_classes():
    """修复重复的班级"""
    print("\n=== 修复重复的班级 ===")
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 查找重复的班级
    cursor.execute('''
        SELECT class_name, grade, COUNT(*) as count
        FROM classes
        GROUP BY class_name, grade
        HAVING COUNT(*) > 1
    ''')
    
    duplicate_groups = cursor.fetchall()
    
    for class_name, grade, count in duplicate_groups:
        print(f"处理重复班级: {class_name} ({grade}) - {count} 个")
        
        # 获取重复班级的详细信息
        cursor.execute('''
            SELECT id, created_at, current_student_count 
            FROM classes 
            WHERE class_name = ? AND grade = ?
            ORDER BY created_at ASC
        ''', (class_name, grade))
        
        duplicates = cursor.fetchall()
        
        if len(duplicates) > 1:
            # 保留第一个创建的班级
            keep_class = duplicates[0]
            delete_classes = duplicates[1:]
            
            print(f"  保留班级ID {keep_class[0]} (创建时间: {keep_class[1]})")
            
            for dup in delete_classes:
                class_id = dup[0]
                
                # 将该班级的学生关联转移到保留的班级
                cursor.execute('''
                    UPDATE student_class_relations 
                    SET class_id = ? 
                    WHERE class_id = ?
                ''', (keep_class[0], class_id))
                
                # 删除重复的班级
                cursor.execute('DELETE FROM classes WHERE id = ?', (class_id,))
                print(f"  删除班级ID {class_id}，学生关联已转移")
    
    conn.commit()
    print(f"✅ 修复了 {len(duplicate_groups)} 组重复班级")
    
    conn.close()

def update_class_student_counts():
    """更新班级学生人数"""
    print("\n=== 更新班级学生人数 ===")
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 重新计算所有班级的学生人数
    cursor.execute('''
        UPDATE classes 
        SET current_student_count = (
            SELECT COUNT(*) 
            FROM student_class_relations 
            WHERE class_id = classes.id
        )
    ''')
    
    affected_rows = cursor.rowcount
    conn.commit()
    
    print(f"✅ 更新了 {affected_rows} 个班级的学生人数")
    
    conn.close()

def verify_fixes():
    """验证修复结果"""
    print("\n=== 验证修复结果 ===")
    
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 检查重复学生关联
    cursor.execute('''
        SELECT COUNT(*) 
        FROM (
            SELECT student_id 
            FROM student_class_relations 
            GROUP BY student_id 
            HAVING COUNT(*) > 1
        )
    ''')
    
    duplicate_students = cursor.fetchone()[0]
    print(f"重复学生关联: {duplicate_students} 个")
    
    # 检查重复班级
    cursor.execute('''
        SELECT COUNT(*) 
        FROM (
            SELECT class_name, grade 
            FROM classes 
            GROUP BY class_name, grade 
            HAVING COUNT(*) > 1
        )
    ''')
    
    duplicate_classes = cursor.fetchone()[0]
    print(f"重复班级: {duplicate_classes} 个")
    
    # 显示班级统计
    cursor.execute('''
        SELECT 
            COUNT(*) as total_classes,
            SUM(current_student_count) as total_students
        FROM classes
    ''')
    
    stats = cursor.fetchone()
    print(f"总班级数: {stats[0]}")
    print(f"总学生数: {stats[1]}")
    
    conn.close()

if __name__ == "__main__":
    fix_duplicate_student_relations()
    fix_duplicate_classes()
    update_class_student_counts()
    verify_fixes()