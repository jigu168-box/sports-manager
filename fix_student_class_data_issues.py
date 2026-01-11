#!/usr/bin/env python3
"""
修复学生-班级数据问题
"""

import sqlite3

def fix_student_class_data_issues():
    """修复学生-班级数据问题"""
    
    print("=== 修复学生-班级数据问题 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查重复的学生-班级关系
        print("\n1. 检查重复的学生-班级关系:")
        cursor.execute("""
            SELECT student_id, class_id, COUNT(*) as count
            FROM student_class_relations 
            WHERE is_current = 1
            GROUP BY student_id, class_id
            HAVING COUNT(*) > 1
        """)
        duplicates = cursor.fetchall()
        
        if duplicates:
            print(f"  发现 {len(duplicates)} 组重复关系:")
            for student_id, class_id, count in duplicates:
                print(f"    学生ID:{student_id} - 班级ID:{class_id} - 重复:{count}次")
        else:
            print("  ✅ 没有发现重复的学生-班级关系")
        
        # 2. 检查一个学生分配到多个班级的情况
        print("\n2. 检查学生多班级分配:")
        cursor.execute("""
            SELECT student_id, COUNT(DISTINCT class_id) as class_count
            FROM student_class_relations 
            WHERE is_current = 1
            GROUP BY student_id
            HAVING COUNT(DISTINCT class_id) > 1
        """)
        multi_class_students = cursor.fetchall()
        
        if multi_class_students:
            print(f"  发现 {len(multi_class_students)} 个学生分配到多个班级:")
            for student_id, class_count in multi_class_students[:10]:  # 只显示前10个
                cursor.execute("""
                    SELECT s.real_name, c.class_code, c.class_name
                    FROM students s
                    JOIN student_class_relations scr ON s.id = scr.student_id
                    JOIN classes c ON scr.class_id = c.id
                    WHERE s.id = ? AND scr.is_current = 1
                """, (student_id,))
                student_classes = cursor.fetchall()
                
                if student_classes:
                    name = student_classes[0][0]
                    classes = [f"{row[1]}({row[2]})" for row in student_classes]
                    print(f"    学生:{name} (ID:{student_id}) - 分配到 {class_count} 个班级: {', '.join(classes)}")
        else:
            print("  ✅ 没有学生分配到多个班级")
        
        # 3. 修复班级编码与年级编码不匹配的问题
        print("\n3. 修复班级编码与年级编码不匹配:")
        cursor.execute("""
            SELECT id, class_code, grade_code, class_name
            FROM classes
            WHERE substr(class_code, 1, 2) != grade_code AND length(class_code) >= 2
        """)
        mismatched_classes = cursor.fetchall()
        
        if mismatched_classes:
            print(f"  发现 {len(mismatched_classes)} 个不匹配的班级，正在修复:")
            for class_id, class_code, old_grade_code, class_name in mismatched_classes:
                correct_grade_code = class_code[:2]
                print(f"    班级ID:{class_id} | 编码:{class_code} | 旧年级:{old_grade_code} -> 新年级:{correct_grade_code}")
                
                # 更新年级编码
                cursor.execute("""
                    UPDATE classes 
                    SET grade_code = ?
                    WHERE id = ?
                """, (correct_grade_code, class_id))
            
            conn.commit()
            print("  ✅ 年级编码修复完成")
        else:
            print("  ✅ 所有班级的年级编码都正确")
        
        # 4. 检查是否需要创建更多年级的班级
        print("\n4. 检查年级覆盖情况:")
        cursor.execute("""
            SELECT DISTINCT grade_code FROM classes ORDER BY grade_code
        """)
        existing_grades = [row[0] for row in cursor.fetchall()]
        print(f"  现有年级: {existing_grades}")
        
        expected_grades = ['11', '12', '13', '14', '15', '16']  # 小学1-6年级
        missing_grades = [g for g in expected_grades if g not in existing_grades]
        
        if missing_grades:
            print(f"  缺少年级: {missing_grades}")
            print(f"  注意: 您提到应该有11-16的24个班级，但数据库中只有 {len(existing_grades)} 个年级")
        else:
            print("  ✅ 所有预期年级都存在")
        
        # 5. 统计修复后的数据
        print("\n5. 修复后的数据统计:")
        cursor.execute("""
            SELECT c.grade_code, COUNT(DISTINCT c.id) as class_count, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        grade_stats = cursor.fetchall()
        
        total_classes = 0
        total_students = 0
        for grade_code, class_count, student_count in grade_stats:
            print(f"    年级 {grade_code}: {class_count} 个班级, {student_count} 个学生")
            total_classes += class_count
            total_students += student_count
        
        print(f"\n  总计: {total_classes} 个班级, {total_students} 个学生关系")
        
        # 6. 检查学生表总数
        cursor.execute("SELECT COUNT(*) FROM students")
        actual_students = cursor.fetchone()[0]
        print(f"  学生表实际人数: {actual_students}")
        
        if actual_students != total_students:
            print(f"  ⚠️  学生表人数({actual_students}) 与关系表人数({total_students})不匹配")
            print(f"      这可能是因为有学生被分配到多个班级")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 操作失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    fix_student_class_data_issues()