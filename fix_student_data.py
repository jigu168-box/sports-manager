#!/usr/bin/env python3
"""
修复学生数据问题
- 为学生添加缺失的姓名
- 为学生分配年级
- 为班级添加编码
"""

import sqlite3
import random
from datetime import datetime, date

def fix_student_data():
    """修复学生数据"""
    print("🔧 开始修复学生数据...")
    print("=" * 50)
    
    # 连接数据库
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 1. 修复学生姓名（为空的real_name添加随机姓名）
        print("\n1️⃣ 修复学生姓名...")
        
        # 获取没有姓名的学生
        cursor.execute("SELECT id, student_no FROM students WHERE real_name IS NULL OR real_name = ''")
        students_without_name = cursor.fetchall()
        
        print(f"发现 {len(students_without_name)} 个学生缺少姓名")
        
        # 中文姓名列表
        surnames = ['张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴', '徐', '孙', '马', '朱', '胡', '林', '郭', '何', '高', '罗']
        given_names = ['伟', '芳', '娜', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '娟', '涛', '明', '超', '秀英', '霞', '平']
        
        for student_id, student_no in students_without_name:
            # 生成随机姓名
            surname = random.choice(surnames)
            given_name = random.choice(given_names)
            full_name = f"{surname}{given_name}"
            
            # 更新学生姓名
            cursor.execute(
                "UPDATE students SET real_name = ? WHERE id = ?",
                (full_name, student_id)
            )
            print(f"  学生 {student_no} -> {full_name}")
        
        # 2. 为班级添加编码
        print("\n2️⃣ 修复班级编码...")
        
        # 获取没有编码的班级
        cursor.execute("SELECT id, class_name, grade FROM classes WHERE class_code IS NULL OR class_code = ''")
        classes_without_code = cursor.fetchall()
        
        print(f"发现 {len(classes_without_code)} 个班级缺少编码")
        
        for class_id, class_name, grade in classes_without_code:
            # 生成班级编码（格式：年级+学校代码+班级序号）
            # 例如：11013 = 11年级 + 01学校 + 3班
            if grade:
                grade_code = str(grade).zfill(2)  # 年级补零到2位
            else:
                grade_code = "01"  # 默认年级
            
            school_code = "01"  # 学校代码
            class_sequence = str(class_id).zfill(1)  # 班级序号
            
            class_code = f"{grade_code}{school_code}{class_sequence}"
            
            # 更新班级编码
            cursor.execute(
                "UPDATE classes SET class_code = ? WHERE id = ?",
                (class_code, class_id)
            )
            print(f"  班级 {class_name} -> {class_code}")
        
        # 3. 为学生分配到班级（随机分配）
        print("\n3️⃣ 为学生分配班级...")
        
        # 获取所有班级
        cursor.execute("SELECT id, class_name FROM classes")
        all_classes = cursor.fetchall()
        
        if all_classes:
            # 获取没有班级的学生（通过student_class_relations表检查）
            cursor.execute("""
                SELECT s.id, s.real_name 
                FROM students s 
                LEFT JOIN student_class_relations scr ON s.id = scr.student_id 
                WHERE scr.student_id IS NULL 
                LIMIT 50
            """)
            students_without_class = cursor.fetchall()
            
            print(f"发现 {len(students_without_class)} 个学生没有班级分配")
            
            current_year = datetime.now().year
            academic_year = f"{current_year}-{current_year + 1}"
            
            for student_id, student_name in students_without_class:
                # 随机选择一个班级
                class_id, class_name = random.choice(all_classes)
                
                # 检查是否已经存在关联
                cursor.execute(
                    "SELECT id FROM student_class_relations WHERE student_id = ? AND class_id = ?",
                    (student_id, class_id)
                )
                existing = cursor.fetchone()
                
                if not existing:
                    # 添加学生班级关联
                    cursor.execute("""
                        INSERT INTO student_class_relations 
                        (student_id, class_id, academic_year, join_date, is_current) 
                        VALUES (?, ?, ?, ?, ?)
                    """, (student_id, class_id, academic_year, date.today(), True))
                    
                    print(f"  学生 {student_name} -> 班级 {class_name}")
        
        # 4. 更新班级学生数量
        print("\n4️⃣ 更新班级学生数量...")
        
        cursor.execute("""
            UPDATE classes 
            SET current_student_count = (
                SELECT COUNT(*) 
                FROM student_class_relations scr 
                WHERE scr.class_id = classes.id 
                AND scr.is_current = 1
            )
        """)
        
        # 提交更改
        conn.commit()
        
        # 5. 验证修复结果
        print("\n5️⃣ 验证修复结果...")
        
        # 检查学生姓名
        cursor.execute("SELECT COUNT(*) FROM students WHERE real_name IS NULL OR real_name = ''")
        students_without_name_count = cursor.fetchone()[0]
        print(f"  剩余无姓名学生: {students_without_name_count}")
        
        # 检查班级编码
        cursor.execute("SELECT COUNT(*) FROM classes WHERE class_code IS NULL OR class_code = ''")
        classes_without_code_count = cursor.fetchone()[0]
        print(f"  剩余无编码班级: {classes_without_code_count}")
        
        # 检查班级学生数
        cursor.execute("SELECT class_name, current_student_count FROM classes")
        class_counts = cursor.fetchall()
        print(f"  班级学生数统计:")
        for class_name, count in class_counts:
            print(f"    {class_name}: {count or 0}人")
        
        print("\n✅ 学生数据修复完成！")
        
    except Exception as e:
        print(f"❌ 修复过程出错: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print("=" * 50)
    print("🏁 数据修复结束")

if __name__ == "__main__":
    fix_student_data()