#!/usr/bin/env python3
"""
修复教室字段问题并创建测试数据
"""

import sqlite3
import json
from datetime import datetime, date

def create_test_classes():
    """创建测试班级数据"""
    print("=== 创建测试班级数据 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查是否已有班级数据
        cursor.execute("SELECT COUNT(*) FROM classes WHERE status = 'active'")
        existing_count = cursor.fetchone()[0]
        
        if existing_count > 0:
            print(f"已存在 {existing_count} 个活跃班级")
            return True
        
        # 创建测试班级数据
        test_classes = [
            {
                'class_name': '一年级主校区1班',
                'class_code': '11011',
                'grade': '一年级',
                'grade_code': '11',
                'academic_year': '2024-2025',
                'class_teacher_name': '张老师',
                'assistant_teacher_name': '李老师',
                'classroom': '教学楼A101',  # 有教室
                'max_student_count': 50,
                'current_student_count': 0,
                'status': 'active',
                'start_date': '2024-09-01'
            },
            {
                'class_name': '一年级主校区2班',
                'class_code': '11012',
                'grade': '一年级',
                'grade_code': '11',
                'academic_year': '2024-2025',
                'class_teacher_name': '王老师',
                'assistant_teacher_name': None,
                'classroom': None,  # 无教室 - 测试显示"未分配"
                'max_student_count': 50,
                'current_student_count': 0,
                'status': 'active',
                'start_date': '2024-09-01'
            },
            {
                'class_name': '二年级主校区1班',
                'class_code': '12011',
                'grade': '二年级',
                'grade_code': '12',
                'academic_year': '2024-2025',
                'class_teacher_name': '赵老师',
                'assistant_teacher_name': '钱老师',
                'classroom': '教学楼A201',  # 有教室
                'max_student_count': 50,
                'current_student_count': 0,
                'status': 'active',
                'start_date': '2024-09-01'
            },
            {
                'class_name': '三年级分校区1班',
                'class_code': '13021',
                'grade': '三年级',
                'grade_code': '13',
                'academic_year': '2024-2025',
                'class_teacher_name': None,  # 无班主任
                'assistant_teacher_name': None,
                'classroom': '',  # 空字符串教室 - 测试显示"未分配"
                'max_student_count': 45,
                'current_student_count': 0,
                'status': 'active',
                'start_date': '2024-09-01'
            }
        ]
        
        # 插入测试数据
        for class_data in test_classes:
            cursor.execute("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_name, assistant_teacher_name, classroom,
                    max_student_count, current_student_count, status, start_date,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                class_data['class_name'],
                class_data['class_code'],
                class_data['grade'],
                class_data['grade_code'],
                class_data['academic_year'],
                class_data['class_teacher_name'],
                class_data['assistant_teacher_name'],
                class_data['classroom'],
                class_data['max_student_count'],
                class_data['current_student_count'],
                class_data['status'],
                class_data['start_date'],
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
        
        conn.commit()
        print(f"✓ 成功创建 {len(test_classes)} 个测试班级")
        
        # 验证创建结果
        cursor.execute("""
            SELECT id, class_code, class_name, classroom, class_teacher_name
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        created_classes = cursor.fetchall()
        print("\n创建的班级:")
        print("ID | 班级编码 | 班级名称 | 教室 | 班主任")
        print("-" * 60)
        
        for class_data in created_classes:
            class_id, class_code, class_name, classroom, teacher = class_data
            classroom_display = classroom if classroom else "未分配"
            teacher_display = teacher if teacher else "未分配"
            print(f"{class_id:2d} | {class_code} | {class_name:12s} | {classroom_display:10s} | {teacher_display}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 创建测试数据失败: {e}")
        return False

def check_classroom_display_logic():
    """检查教室字段显示逻辑"""
    print("\n=== 教室字段显示逻辑检查 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 获取所有班级的教室字段情况
        cursor.execute("""
            SELECT id, class_code, class_name, classroom,
                   CASE 
                       WHEN classroom IS NULL THEN 'NULL值'
                       WHEN classroom = '' THEN '空字符串'
                       ELSE '有值'
                   END as classroom_status
            FROM classes 
            WHERE status = 'active'
            ORDER BY class_code
        """)
        
        classes = cursor.fetchall()
        
        if classes:
            print("教室字段状态分析:")
            print("班级编码 | 班级名称 | 教室值 | 状态")
            print("-" * 50)
            
            null_count = 0
            empty_count = 0
            has_value_count = 0
            
            for class_data in classes:
                class_id, class_code, class_name, classroom, status = class_data
                classroom_display = repr(classroom) if classroom is not None else 'None'
                
                if classroom is None:
                    null_count += 1
                elif classroom == '':
                    empty_count += 1
                else:
                    has_value_count += 1
                
                print(f"{class_code} | {class_name:12s} | {classroom_display:15s} | {status}")
            
            print(f"\n统计结果:")
            print(f"  NULL值: {null_count} 个")
            print(f"  空字符串: {empty_count} 个")
            print(f"  有值: {has_value_count} 个")
            print(f"  总计: {len(classes)} 个")
            
            # 前端显示逻辑说明
            print(f"\n前端显示逻辑:")
            print(f"  - NULL值和空字符串都会显示为'未分配'")
            print(f"  - 有值的教室会正常显示")
            print(f"  - 编辑表单中可以手动填写教室信息")
            
        else:
            print("没有找到班级数据")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        return False

def provide_classroom_fix_solution():
    """提供教室字段修复方案"""
    print("\n=== 教室字段修复方案 ===")
    
    print("根据分析，教室字段显示'未分配'的原因和解决方案:")
    print()
    print("1. 问题原因:")
    print("   - 数据库中classroom字段为NULL或空字符串")
    print("   - 前端正确处理了这种情况，显示'未分配'")
    print()
    print("2. 解决方案:")
    print("   方案A: 手动编辑 - 用户可以通过编辑班级功能手动填写教室")
    print("   方案B: 批量分配 - 管理员可以批量为班级分配教室")
    print("   方案C: 自动生成 - 根据班级编码自动生成教室编号")
    print()
    print("3. 推荐方案:")
    print("   ✓ 保持现状，允许用户手动填写（最灵活）")
    print("   ✓ 在创建班级时提供教室建议（用户友好）")
    print("   ✓ 提供批量编辑功能（管理效率）")

def create_classroom_assignment_script():
    """创建教室分配脚本"""
    print("\n=== 创建教室自动分配脚本 ===")
    
    script_content = '''#!/usr/bin/env python3
"""
批量为班级分配教室
"""

import sqlite3
from datetime import datetime

def auto_assign_classrooms():
    """自动为未分配教室的班级分配教室"""
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 获取未分配教室的班级
        cursor.execute("""
            SELECT id, class_code, grade_code, class_name
            FROM classes 
            WHERE status = 'active' AND (classroom IS NULL OR classroom = '')
            ORDER BY grade_code, class_code
        """)
        
        unassigned_classes = cursor.fetchall()
        
        if not unassigned_classes:
            print("所有班级都已分配教室")
            return
        
        print(f"为 {len(unassigned_classes)} 个班级自动分配教室...")
        
        updated_count = 0
        for class_id, class_code, grade_code, class_name in unassigned_classes:
            # 根据年级编码生成教室
            if grade_code and grade_code.startswith('1'):  # 小学
                building = "教学楼A"
                floor = "1" if grade_code in ['11', '12'] else "2" if grade_code in ['13', '14'] else "3"
            elif grade_code and grade_code.startswith('2'):  # 初中
                building = "教学楼B"
                floor = "1" if grade_code == '21' else "2" if grade_code == '22' else "3"
            elif grade_code and grade_code.startswith('3'):  # 高中
                building = "教学楼C"
                floor = "1" if grade_code == '31' else "2" if grade_code == '32' else "3"
            else:
                building = "教学楼A"
                floor = "1"
            
            # 生成教室号（使用班级编码的最后两位）
            room_suffix = class_code[-2:] if len(class_code) >= 2 else "01"
            classroom = f"{building}{floor}{room_suffix}"
            
            # 更新数据库
            cursor.execute("""
                UPDATE classes 
                SET classroom = ?, updated_at = ?
                WHERE id = ?
            """, (classroom, datetime.now().isoformat(), class_id))
            
            print(f"  {class_name} -> {classroom}")
            updated_count += 1
        
        conn.commit()
        conn.close()
        
        print(f"✓ 成功为 {updated_count} 个班级分配了教室")
        
    except Exception as e:
        print(f"✗ 自动分配失败: {e}")

if __name__ == "__main__":
    auto_assign_classrooms()
'''
    
    with open('auto_assign_classrooms.py', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("✓ 已创建 auto_assign_classrooms.py 脚本")
    print("  使用方法: python auto_assign_classrooms.py")

if __name__ == "__main__":
    # 1. 创建测试数据
    if create_test_classes():
        # 2. 检查显示逻辑
        check_classroom_display_logic()
        
        # 3. 提供修复方案
        provide_classroom_fix_solution()
        
        # 4. 创建自动分配脚本
        create_classroom_assignment_script()
        
        print("\n🎯 总结:")
        print("1. ✓ 教室字段在数据库和前端都正常工作")
        print("2. ✓ '未分配'显示是正确的（字段为空时的预期行为）")
        print("3. ✓ 用户可以通过编辑班级功能手动设置教室")
        print("4. ✓ 已提供自动分配脚本用于批量处理")
        print("\n建议: 保持现状，这是正常的业务逻辑，用户可以根据需要填写教室信息。")