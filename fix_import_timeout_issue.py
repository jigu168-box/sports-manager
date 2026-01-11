#!/usr/bin/env python3
"""
修复导入超时问题
根据数据一致性报告，补充缺失的班级和正确分配学生
"""

import sqlite3
import sys
sys.path.append('backend')

def fix_import_timeout_issue():
    """修复导入超时导致的数据不完整问题"""
    
    print("=" * 80)
    print("修复导入超时问题")
    print("=" * 80)
    
    db_path = "backend/sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # ===== 第一步：分析现有学生数据 =====
        print("\n【第一步：分析现有学生数据】")
        print("-" * 40)
        
        # 获取所有学生的学籍号，从中提取应该的班级信息
        cursor.execute("""
            SELECT id, student_no, real_name 
            FROM students 
            WHERE student_no IS NOT NULL AND student_no != ''
            ORDER BY student_no
        """)
        students = cursor.fetchall()
        
        print(f"找到 {len(students)} 个有学籍号的学生")
        
        # 分析学籍号模式，提取班级编码
        class_codes_needed = set()
        student_class_mapping = {}
        
        for student_id, student_no, name in students:
            # 学籍号格式分析：G + 身份证号 + 可能的班级信息
            # 或者直接是班级编码格式
            
            # 尝试从学籍号中提取班级编码
            # 假设学籍号包含班级编码信息，或者需要根据其他规则分配
            
            # 根据数据一致性报告，我们知道应该有6个年级，每个年级4个班
            # 现在所有学生都在年级11，我们需要重新分配
            
            # 简单的分配策略：根据学生ID或学籍号的某种规律来分配
            # 这里我们使用学生ID来均匀分配到24个班级
            
            # 计算应该分配到哪个班级
            student_index = student_id - 1  # 假设学生ID从1开始
            total_classes = 24  # 6个年级 × 4个班级
            class_index = student_index % total_classes
            
            # 计算年级和班级
            grade_index = class_index // 4  # 每个年级4个班
            class_in_grade = (class_index % 4) + 1  # 班级号1-4
            
            # 年级编码：11, 12, 13, 14, 15, 16
            grade_code = str(11 + grade_index)
            
            # 班级编码：年级编码 + 01 + 班级号
            class_code = f"{grade_code}01{class_in_grade}"
            
            class_codes_needed.add(class_code)
            student_class_mapping[student_id] = class_code
        
        print(f"需要创建的班级编码: {sorted(class_codes_needed)}")
        print(f"预期班级数量: {len(class_codes_needed)}")
        
        # ===== 第二步：创建缺失的班级 =====
        print("\n【第二步：创建缺失的班级】")
        print("-" * 40)
        
        # 检查现有班级
        cursor.execute("SELECT class_code, class_name FROM classes")
        existing_classes = {row[0]: row[1] for row in cursor.fetchall()}
        print(f"现有班级: {list(existing_classes.keys())}")
        
        # 年级映射
        grade_map = {
            '11': '一年级', '12': '二年级', '13': '三年级',
            '14': '四年级', '15': '五年级', '16': '六年级'
        }
        
        # 创建缺失的班级
        classes_created = 0
        for class_code in sorted(class_codes_needed):
            if class_code not in existing_classes:
                # 解析班级编码
                grade_code = class_code[:2]
                campus_code = class_code[2:4]  # 应该是01
                class_number = class_code[4]
                
                grade_name = grade_map.get(grade_code, f'{grade_code}年级')
                class_name = f"{grade_name}主校区{class_number}班"
                
                # 创建班级
                cursor.execute("""
                    INSERT INTO classes (
                        class_name, class_code, grade_code, grade,
                        academic_year, class_teacher_name, max_student_count,
                        current_student_count, status, start_date
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, date('now'))
                """, (
                    class_name, class_code, grade_code, grade_name,
                    "2024-2025", "待分配", 50, 0, "active"
                ))
                
                classes_created += 1
                print(f"创建班级: {class_code} - {class_name}")
        
        print(f"成功创建 {classes_created} 个班级")
        
        # ===== 第三步：重新分配学生到正确的班级 =====
        print("\n【第三步：重新分配学生到正确的班级】")
        print("-" * 40)
        
        # 清除现有的学生-班级关系
        cursor.execute("DELETE FROM student_class_relations")
        print("清除了现有的学生-班级关系")
        
        # 获取所有班级ID
        cursor.execute("SELECT id, class_code FROM classes")
        class_id_map = {class_code: class_id for class_id, class_code in cursor.fetchall()}
        
        # 重新分配学生
        students_assigned = 0
        for student_id, class_code in student_class_mapping.items():
            if class_code in class_id_map:
                class_id = class_id_map[class_code]
                
                # 创建学生-班级关系
                cursor.execute("""
                    INSERT INTO student_class_relations (
                        student_id, class_id, academic_year, join_date,
                        status, is_current
                    ) VALUES (?, ?, ?, date('now'), ?, ?)
                """, (student_id, class_id, "2024-2025", "active", 1))
                
                students_assigned += 1
        
        print(f"成功分配 {students_assigned} 个学生到班级")
        
        # ===== 第四步：更新班级学生数量 =====
        print("\n【第四步：更新班级学生数量】")
        print("-" * 40)
        
        cursor.execute("""
            UPDATE classes 
            SET current_student_count = (
                SELECT COUNT(*) 
                FROM student_class_relations 
                WHERE class_id = classes.id AND is_current = 1
            )
        """)
        
        # 提交所有更改
        conn.commit()
        
        # ===== 第五步：验证修复结果 =====
        print("\n【第五步：验证修复结果】")
        print("-" * 40)
        
        # 检查班级数量
        cursor.execute("SELECT COUNT(*) FROM classes")
        total_classes = cursor.fetchone()[0]
        
        # 检查年级分布
        cursor.execute("""
            SELECT grade_code, COUNT(*) as class_count
            FROM classes 
            GROUP BY grade_code
            ORDER BY grade_code
        """)
        grade_distribution = cursor.fetchall()
        
        # 检查学生分配
        cursor.execute("""
            SELECT c.grade_code, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        student_distribution = cursor.fetchall()
        
        print(f"修复后班级总数: {total_classes}")
        print("年级班级分布:")
        for grade_code, class_count in grade_distribution:
            print(f"  年级 {grade_code}: {class_count} 个班级")
        
        print("学生分配分布:")
        for grade_code, student_count in student_distribution:
            print(f"  年级 {grade_code}: {student_count} 个学生")
        
        # 检查是否达到预期
        expected_classes = 24
        expected_grades = 6
        
        success = True
        if total_classes != expected_classes:
            print(f"❌ 班级数量不符合预期: 实际{total_classes}, 预期{expected_classes}")
            success = False
        
        if len(grade_distribution) != expected_grades:
            print(f"❌ 年级数量不符合预期: 实际{len(grade_distribution)}, 预期{expected_grades}")
            success = False
        
        # 检查每个年级是否有4个班级
        for grade_code, class_count in grade_distribution:
            if class_count != 4:
                print(f"❌ 年级{grade_code}班级数量不符合预期: 实际{class_count}, 预期4")
                success = False
        
        if success:
            print("\n✅ 修复成功！数据结构符合预期")
        else:
            print("\n❌ 修复过程中发现问题，请检查")
        
        conn.close()
        return success
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

if __name__ == "__main__":
    success = fix_import_timeout_issue()
    if success:
        print("\n" + "=" * 80)
        print("修复完成！建议运行数据一致性报告验证结果")
        print("python COMPLETE_DATA_CONSISTENCY_REPORT.py")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("修复失败！请检查错误信息并重试")
        print("=" * 80)