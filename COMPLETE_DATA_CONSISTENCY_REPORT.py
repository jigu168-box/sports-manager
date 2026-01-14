#!/usr/bin/env python3
"""
完整数据一致性报告
核对数据库中的数据是否与用户描述的一致
用户描述：导入了816条学生数据，包含11-16六个年级，每个年级4个班（主校区1-4班），共24个班级
"""

import sqlite3
import sys
sys.path.append('sports-api')

def generate_complete_data_report():
    """生成完整数据一致性报告"""
    
    print("=" * 80)
    print("完整数据一致性报告")
    print("=" * 80)
    
    db_path = "sports-api/sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # ===== 第一部分：基础数据统计 =====
        print("\n【第一部分：基础数据统计】")
        print("-" * 40)
        
        # 学生总数
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        # 班级总数
        cursor.execute("SELECT COUNT(*) FROM classes")
        total_classes = cursor.fetchone()[0]
        
        # 学生-班级关系总数
        cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
        total_relations = cursor.fetchone()[0]
        
        print(f"学生总数: {total_students} (用户描述: 816)")
        print(f"班级总数: {total_classes} (用户描述: 24)")
        print(f"当前有效学生-班级关系: {total_relations}")
        
        # 数据一致性检查
        print(f"\n基础数据一致性:")
        print(f"  ✅ 学生数量匹配" if total_students == 816 else f"  ❌ 学生数量不匹配: 实际{total_students}, 预期816")
        print(f"  ✅ 班级数量匹配" if total_classes == 24 else f"  ❌ 班级数量不匹配: 实际{total_classes}, 预期24")
        
        # ===== 第二部分：年级分布分析 =====
        print("\n【第二部分：年级分布分析】")
        print("-" * 40)
        
        # 检查年级分布
        cursor.execute("""
            SELECT grade_code, COUNT(*) as class_count
            FROM classes 
            GROUP BY grade_code
            ORDER BY grade_code
        """)
        actual_grades = cursor.fetchall()
        
        expected_grades = ['11', '12', '13', '14', '15', '16']
        actual_grade_codes = [row[0] for row in actual_grades]
        
        print("实际年级分布:")
        for grade_code, class_count in actual_grades:
            print(f"  年级 {grade_code}: {class_count} 个班级")
        
        print(f"\n预期年级分布:")
        for grade in expected_grades:
            print(f"  年级 {grade}: 4 个班级")
        
        print(f"\n年级一致性检查:")
        missing_grades = [g for g in expected_grades if g not in actual_grade_codes]
        extra_grades = [g for g in actual_grade_codes if g not in expected_grades]
        
        if not missing_grades and not extra_grades:
            print("  ✅ 年级分布完全匹配")
        else:
            if missing_grades:
                print(f"  ❌ 缺少年级: {missing_grades}")
            if extra_grades:
                print(f"  ❌ 多余年级: {extra_grades}")
        
        # ===== 第三部分：班级详细分析 =====
        print("\n【第三部分：班级详细分析】")
        print("-" * 40)
        
        # 检查每个年级的班级编码
        cursor.execute("""
            SELECT grade_code, class_code, class_name, 
                   COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.grade_code, c.class_code, c.class_name
            ORDER BY c.grade_code, c.class_code
        """)
        all_classes = cursor.fetchall()
        
        print("实际班级分布:")
        current_grade = None
        for grade_code, class_code, class_name, student_count in all_classes:
            if grade_code != current_grade:
                print(f"\n  年级 {grade_code}:")
                current_grade = grade_code
            print(f"    {class_code} - {class_name} ({student_count}人)")
        
        # 检查班级编码规范性
        print(f"\n班级编码规范性检查:")
        
        # 按年级分组检查
        grade_class_map = {}
        for grade_code, class_code, class_name, student_count in all_classes:
            if grade_code not in grade_class_map:
                grade_class_map[grade_code] = []
            grade_class_map[grade_code].append((class_code, class_name, student_count))
        
        for grade in expected_grades:
            if grade in grade_class_map:
                classes_in_grade = grade_class_map[grade]
                print(f"\n  年级 {grade} ({len(classes_in_grade)} 个班级):")
                
                # 检查是否有主校区1-4班
                expected_codes = [f"{grade}011", f"{grade}012", f"{grade}013", f"{grade}014"]
                actual_codes = [cls[0] for cls in classes_in_grade]
                
                for i, expected_code in enumerate(expected_codes):
                    class_num = i + 1
                    if expected_code in actual_codes:
                        # 找到对应的班级信息
                        class_info = next((cls for cls in classes_in_grade if cls[0] == expected_code), None)
                        if class_info:
                            print(f"    ✅ 主校区{class_num}班: {class_info[0]} ({class_info[2]}人)")
                    else:
                        print(f"    ❌ 缺少主校区{class_num}班: {expected_code}")
                
                # 检查是否有额外的班级
                extra_codes = [code for code in actual_codes if code not in expected_codes]
                if extra_codes:
                    print(f"    ⚠️  额外班级: {extra_codes}")
            else:
                print(f"\n  年级 {grade}: ❌ 完全缺失")
        
        # ===== 第四部分：学生分配分析 =====
        print("\n【第四部分：学生分配分析】")
        print("-" * 40)
        
        # 按年级统计学生分布
        cursor.execute("""
            SELECT c.grade_code, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        grade_student_counts = cursor.fetchall()
        
        print("各年级学生分布:")
        total_assigned_students = 0
        for grade_code, student_count in grade_student_counts:
            print(f"  年级 {grade_code}: {student_count} 人")
            total_assigned_students += student_count
        
        # 检查未分配学生
        cursor.execute("""
            SELECT COUNT(*) 
            FROM students s
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        unassigned_students = cursor.fetchone()[0]
        
        print(f"\n学生分配统计:")
        print(f"  已分配学生: {total_assigned_students}")
        print(f"  未分配学生: {unassigned_students}")
        print(f"  总计: {total_assigned_students + unassigned_students}")
        
        if total_students == total_assigned_students + unassigned_students:
            print("  ✅ 学生分配数据一致")
        else:
            print("  ❌ 学生分配数据不一致")
        
        # ===== 第五部分：数据质量问题 =====
        print("\n【第五部分：数据质量问题】")
        print("-" * 40)
        
        # 检查重复关系
        cursor.execute("""
            SELECT student_id, class_id, COUNT(*) as count
            FROM student_class_relations 
            WHERE is_current = 1
            GROUP BY student_id, class_id
            HAVING COUNT(*) > 1
        """)
        duplicate_relations = cursor.fetchall()
        
        if duplicate_relations:
            print(f"❌ 发现 {len(duplicate_relations)} 组重复的学生-班级关系")
        else:
            print("✅ 没有重复的学生-班级关系")
        
        # 检查多班级分配
        cursor.execute("""
            SELECT student_id, COUNT(DISTINCT class_id) as class_count
            FROM student_class_relations 
            WHERE is_current = 1
            GROUP BY student_id
            HAVING COUNT(DISTINCT class_id) > 1
        """)
        multi_class_students = cursor.fetchall()
        
        if multi_class_students:
            print(f"❌ 发现 {len(multi_class_students)} 个学生分配到多个班级")
        else:
            print("✅ 没有学生分配到多个班级")
        
        # 检查班级编码与年级编码不匹配
        cursor.execute("""
            SELECT class_code, grade_code, class_name
            FROM classes
            WHERE substr(class_code, 1, 2) != grade_code AND length(class_code) >= 2
        """)
        mismatched_classes = cursor.fetchall()
        
        if mismatched_classes:
            print(f"❌ 发现 {len(mismatched_classes)} 个班级编码与年级编码不匹配:")
            for class_code, grade_code, class_name in mismatched_classes:
                expected_grade = class_code[:2] if class_code else 'N/A'
                print(f"    班级 {class_code}: 存储年级{grade_code}, 应该是{expected_grade}")
        else:
            print("✅ 所有班级编码与年级编码匹配")
        
        # ===== 第六部分：导入环节问题分析 =====
        print("\n【第六部分：导入环节问题分析】")
        print("-" * 40)
        
        # 分析可能的导入问题
        issues = []
        
        if total_classes != 24:
            issues.append(f"班级数量不匹配: 实际{total_classes}, 预期24")
        
        if len(actual_grade_codes) != 6:
            issues.append(f"年级数量不匹配: 实际{len(actual_grade_codes)}, 预期6")
        
        if missing_grades:
            issues.append(f"缺少年级: {missing_grades}")
        
        if duplicate_relations:
            issues.append(f"存在{len(duplicate_relations)}组重复学生-班级关系")
        
        if multi_class_students:
            issues.append(f"存在{len(multi_class_students)}个学生多班级分配")
        
        if issues:
            print("发现的问题:")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
            
            print(f"\n可能的导入环节问题:")
            print("  1. 班级数据导入不完整 - 可能只导入了部分年级的班级")
            print("  2. 学生-班级关系导入时出现重复 - 可能多次执行了导入操作")
            print("  3. 数据清理不彻底 - 可能存在历史数据残留")
            print("  4. 导入脚本逻辑错误 - 可能没有正确处理年级13-16的数据")
        else:
            print("✅ 没有发现明显的数据问题")
        
        # ===== 第七部分：建议的修复方案 =====
        print("\n【第七部分：建议的修复方案】")
        print("-" * 40)
        
        if issues:
            print("建议的修复步骤:")
            print("  1. 检查原始导入数据源，确认是否包含完整的24个班级")
            print("  2. 清理重复的学生-班级关系数据")
            print("  3. 补充缺失的年级和班级数据")
            print("  4. 重新分配学生到正确的班级")
            print("  5. 验证修复后的数据一致性")
        else:
            print("数据状态良好，无需修复")
        
        conn.close()
        
        # ===== 总结 =====
        print("\n" + "=" * 80)
        print("报告总结")
        print("=" * 80)
        
        if total_students == 816 and total_classes == 24 and len(actual_grade_codes) == 6 and not issues:
            print("✅ 数据完全符合预期，无需修复")
        else:
            print("❌ 数据与预期不符，需要进行修复")
            print(f"   - 学生数量: {total_students}/816")
            print(f"   - 班级数量: {total_classes}/24") 
            print(f"   - 年级数量: {len(actual_grade_codes)}/6")
            print(f"   - 数据质量问题: {len(issues)}个")
        
    except Exception as e:
        print(f"❌ 报告生成失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    generate_complete_data_report()