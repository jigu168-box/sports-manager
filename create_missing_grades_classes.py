#!/usr/bin/env python3
"""
创建缺失的年级和班级
根据班级编码规则创建13-16年级的班级
"""

import sqlite3
import sys
sys.path.append('backend')

def create_missing_grades_classes():
    """创建缺失的年级和班级"""
    
    print("=== 创建缺失的年级和班级 ===")
    
    db_path = "backend/sports_teaching.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 年级映射
        grade_map = {
            "13": "三年级",
            "14": "四年级", 
            "15": "五年级",
            "16": "六年级"
        }
        
        # 校区映射
        campus_map = {
            1: "主校区",
            2: "分校区"
        }
        
        print(f"\n准备创建年级 13-16 的班级...")
        
        created_classes = []
        
        # 为每个年级创建班级
        for grade_code, grade_name in grade_map.items():
            print(f"\n创建年级 {grade_code} ({grade_name}) 的班级:")
            
            # 每个年级创建4个班级 (主校区1-4班)
            for class_num in range(1, 5):
                class_code = f"{grade_code}01{class_num}"  # 格式：年级+0+校区+班级号
                class_name = f"主校区{class_num}班"
                full_class_name = f"{grade_name}{class_name}"
                
                # 检查班级是否已存在
                cursor.execute("SELECT id FROM classes WHERE class_code = ?", (class_code,))
                existing = cursor.fetchone()
                
                if existing:
                    print(f"    班级 {class_code} 已存在，跳过")
                    continue
                
                # 创建班级
                cursor.execute("""
                    INSERT INTO classes (
                        class_name, class_code, grade, grade_code, 
                        academic_year, status, start_date, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
                """, (
                    class_name,      # class_name: 主校区1班
                    class_code,      # class_code: 13011
                    grade_name,      # grade: 三年级
                    grade_code,      # grade_code: 13
                    "2024-2025",     # academic_year
                    "active",        # status
                    "2024-09-01"     # start_date
                ))
                
                created_classes.append((class_code, full_class_name))
                print(f"    ✅ 创建班级: {class_code} ({full_class_name})")
        
        # 为年级12也创建更多班级（目前只有1个班级）
        print(f"\n为年级 12 (二年级) 补充班级:")
        for class_num in range(2, 5):  # 创建2-4班
            class_code = f"1201{class_num}"
            class_name = f"主校区{class_num}班"
            full_class_name = f"二年级{class_name}"
            
            cursor.execute("SELECT id FROM classes WHERE class_code = ?", (class_code,))
            existing = cursor.fetchone()
            
            if existing:
                print(f"    班级 {class_code} 已存在，跳过")
                continue
            
            cursor.execute("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, 
                    academic_year, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """, (
                class_name,      # class_name: 主校区2班
                class_code,      # class_code: 12012
                "二年级",        # grade: 二年级
                "12",           # grade_code: 12
                "2024-2025",    # academic_year
                "active"        # status
            ))
            
            created_classes.append((class_code, full_class_name))
            print(f"    ✅ 创建班级: {class_code} ({full_class_name})")
        
        conn.commit()
        
        print(f"\n✅ 总共创建了 {len(created_classes)} 个班级")
        
        # 统计创建后的班级分布
        print(f"\n创建后的班级分布:")
        cursor.execute("""
            SELECT grade_code, COUNT(*) as class_count
            FROM classes 
            GROUP BY grade_code
            ORDER BY grade_code
        """)
        grade_class_counts = cursor.fetchall()
        
        total_classes = 0
        for grade_code, class_count in grade_class_counts:
            print(f"    年级 {grade_code}: {class_count} 个班级")
            total_classes += class_count
        
        print(f"\n  总计: {total_classes} 个班级")
        
        # 现在重新分配学生到不同年级
        print(f"\n重新分配学生到不同年级...")
        
        # 获取所有学生
        cursor.execute("SELECT id FROM students ORDER BY id")
        all_students = [row[0] for row in cursor.fetchall()]
        
        # 获取所有班级
        cursor.execute("""
            SELECT id, class_code, grade_code 
            FROM classes 
            ORDER BY grade_code, class_code
        """)
        all_classes = cursor.fetchall()
        
        print(f"  总学生数: {len(all_students)}")
        print(f"  总班级数: {len(all_classes)}")
        
        # 平均分配学生到各个班级
        students_per_class = len(all_students) // len(all_classes)
        remaining_students = len(all_students) % len(all_classes)
        
        print(f"  每班平均: {students_per_class} 人，余 {remaining_students} 人")
        
        # 清除现有分配
        cursor.execute("DELETE FROM student_class_relations WHERE is_current = 1")
        
        # 重新分配
        student_index = 0
        for i, (class_id, class_code, grade_code) in enumerate(all_classes):
            # 计算这个班级应该分配多少学生
            class_size = students_per_class
            if i < remaining_students:  # 前几个班级多分配1个学生
                class_size += 1
            
            # 分配学生到这个班级
            for j in range(class_size):
                if student_index < len(all_students):
                    student_id = all_students[student_index]
                    
                    cursor.execute("""
                        INSERT INTO student_class_relations (
                            student_id, class_id, academic_year, is_current, 
                            join_date, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, date('now'), datetime('now'), datetime('now'))
                    """, (
                        student_id,
                        class_id,
                        "2024-2025",
                        1  # is_current = True
                    ))
                    
                    student_index += 1
            
            print(f"    班级 {class_code} (年级{grade_code}): 分配 {class_size} 个学生")
        
        conn.commit()
        
        # 验证重新分配结果
        print(f"\n重新分配后的统计:")
        cursor.execute("""
            SELECT c.grade_code, COUNT(DISTINCT c.id) as class_count, COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.grade_code
            ORDER BY c.grade_code
        """)
        final_stats = cursor.fetchall()
        
        total_assigned = 0
        for grade_code, class_count, student_count in final_stats:
            print(f"    年级 {grade_code}: {class_count} 个班级, {student_count} 个学生")
            total_assigned += student_count
        
        print(f"\n  总分配学生: {total_assigned}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 操作失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    create_missing_grades_classes()