#!/usr/bin/env python3
"""
完整分析班级数据和学生分配
基于班级编码逻辑重新分析
"""

import sqlite3
import sys
sys.path.append('backend')

def analyze_complete_class_data():
    """完整分析班级数据"""
    
    print("=== 完整分析班级数据和学生分配 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查所有班级的详细信息
        print("\n1. 所有班级详细信息:")
        cursor.execute("""
            SELECT id, class_name, class_code, grade_code, grade
            FROM classes 
            ORDER BY class_code
        """)
        all_classes = cursor.fetchall()
        
        print(f"  总班级数: {len(all_classes)}")
        for class_id, class_name, class_code, grade_code, grade in all_classes:
            print(f"    ID:{class_id} | 编码:{class_code} | 年级编码:{grade_code} | 年级:{grade} | 班级名:{class_name}")
        
        # 2. 分析班级编码规律
        print(f"\n2. 班级编码分析:")
        class_codes = [row[2] for row in all_classes if row[2]]
        
        # 按年级编码分组
        grade_codes = {}
        for class_code in class_codes:
            if len(class_code) >= 2:
                grade_part = class_code[:2]  # 前两位是年级编码
                if grade_part not in grade_codes:
                    grade_codes[grade_part] = []
                grade_codes[grade_part].append(class_code)
        
        print(f"  发现的年级编码:")
        for grade_code, codes in sorted(grade_codes.items()):
            print(f"    年级 {grade_code}: {len(codes)} 个班级 - {codes}")
        
        # 3. 检查学生-班级关系
        print(f"\n3. 学生-班级关系分析:")
        cursor.execute("""
            SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1
        """)
        total_relations = cursor.fetchone()[0]
        print(f"  当前有效关系总数: {total_relations}")
        
        # 4. 按班级统计学生分布
        print(f"\n4. 各班级学生分布:")
        cursor.execute("""
            SELECT c.class_code, c.class_name, c.grade_code, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.class_code, c.class_name, c.grade_code
            ORDER BY c.class_code
        """)
        class_student_counts = cursor.fetchall()
        
        grade_totals = {}
        for class_code, class_name, grade_code, student_count in class_student_counts:
            print(f"    {class_code} ({class_name}) - 年级:{grade_code} - 学生:{student_count}人")
            
            # 统计年级总数
            if grade_code not in grade_totals:
                grade_totals[grade_code] = 0
            grade_totals[grade_code] += student_count
        
        print(f"\n5. 年级学生总数统计:")
        for grade_code, total in sorted(grade_totals.items()):
            print(f"    年级 {grade_code}: {total} 人")
        
        # 6. 检查是否有学生没有分配到班级
        print(f"\n6. 未分配班级的学生:")
        cursor.execute("""
            SELECT COUNT(*) 
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        unassigned_count = cursor.fetchone()[0]
        print(f"  未分配班级的学生: {unassigned_count} 人")
        
        # 7. 检查学生总数
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        print(f"  学生表总数: {total_students} 人")
        print(f"  已分配学生: {total_relations} 人")
        
        # 8. 验证数据一致性
        print(f"\n7. 数据一致性验证:")
        if total_students == total_relations + unassigned_count:
            print(f"  ✅ 数据一致: 总学生({total_students}) = 已分配({total_relations}) + 未分配({unassigned_count})")
        else:
            print(f"  ❌ 数据不一致: 总学生({total_students}) ≠ 已分配({total_relations}) + 未分配({unassigned_count})")
        
        # 9. 检查具体的年级编码问题
        print(f"\n8. 年级编码问题诊断:")
        
        # 检查是否有班级的年级编码与班级编码不匹配
        cursor.execute("""
            SELECT class_code, grade_code, class_name
            FROM classes
            WHERE substr(class_code, 1, 2) != grade_code
        """)
        mismatched_classes = cursor.fetchall()
        
        if mismatched_classes:
            print(f"  发现年级编码不匹配的班级:")
            for class_code, grade_code, class_name in mismatched_classes:
                expected_grade = class_code[:2] if class_code else 'N/A'
                print(f"    班级编码:{class_code} | 存储的年级编码:{grade_code} | 应该是:{expected_grade} | 班级名:{class_name}")
        else:
            print(f"  ✅ 所有班级的年级编码都与班级编码匹配")
        
        # 10. 检查班级编码的完整性
        print(f"\n9. 班级编码完整性检查:")
        expected_grades = ['11', '12', '13', '14', '15', '16']  # 小学1-6年级
        
        for grade in expected_grades:
            cursor.execute("""
                SELECT COUNT(*) FROM classes WHERE grade_code = ?
            """, (grade,))
            class_count = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(scr.student_id)
                FROM classes c
                LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
                WHERE c.grade_code = ?
            """, (grade,))
            student_count = cursor.fetchone()[0]
            
            print(f"    年级 {grade}: {class_count} 个班级, {student_count} 个学生")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    analyze_complete_class_data()