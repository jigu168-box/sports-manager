#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建缺失的V1编码班级，解决学生无法分配的问题
"""

import sys
import os
import sqlite3
from datetime import date, datetime

def analyze_student_age_distribution():
    """分析学生年龄分布，确定需要创建哪些年级的班级"""
    print("🔍 分析学生年龄分布...")
    
    db_path = 'sports_teaching.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 查询所有学生的出生日期和年龄
        cursor.execute("""
            SELECT s.id, s.student_no, s.real_name, s.birth_date,
                   scr.class_id
            FROM students s 
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            ORDER BY s.birth_date DESC
        """)
        students = cursor.fetchall()
        
        age_distribution = {}
        grade_distribution = {}
        unassigned_by_age = {}
        
        for student_id, student_no, name, birth_date, class_id in students:
            if not student_no or not student_no.startswith('G'):
                continue
            
            # 从G格式学籍号提取出生信息
            try:
                id_card = student_no[1:]
                birth_year = int(id_card[6:10])
                birth_month = int(id_card[10:12])
                birth_day = int(id_card[12:14])
                
                birth_date_parsed = date(birth_year, birth_month, birth_day)
                
                # 计算年龄
                today = date.today()
                age = today.year - birth_year
                if today.month < birth_month or (today.month == birth_month and today.day < birth_day):
                    age -= 1
                
                # 计算应该所在的年级
                school_age = age - 6  # 6岁入学
                if 0 <= school_age <= 5:
                    grade_level = school_age + 1
                    grade_code = f"1{grade_level}"  # 小学
                elif 6 <= school_age <= 8:
                    grade_level = school_age - 5
                    grade_code = f"2{grade_level}"  # 初中
                elif 9 <= school_age <= 11:
                    grade_level = school_age - 8
                    grade_code = f"3{grade_level}"  # 高中
                else:
                    grade_code = "11"  # 默认一年级
                
                # 统计
                age_distribution[age] = age_distribution.get(age, 0) + 1
                grade_distribution[grade_code] = grade_distribution.get(grade_code, 0) + 1
                
                # 统计未分配的学生
                if not class_id:
                    if age not in unassigned_by_age:
                        unassigned_by_age[age] = []
                    unassigned_by_age[age].append((student_id, name, grade_code))
                
            except Exception as e:
                print(f"  ⚠️  学生 {name} 的学籍号解析失败: {str(e)}")
        
        print(f"\n📊 学生年龄分布:")
        for age in sorted(age_distribution.keys()):
            count = age_distribution[age]
            print(f"  {age}岁: {count} 个学生")
        
        print(f"\n📚 应该所在年级分布:")
        for grade_code in sorted(grade_distribution.keys()):
            count = grade_distribution[grade_code]
            grade_names = {
                "11": "一年级", "12": "二年级", "13": "三年级",
                "14": "四年级", "15": "五年级", "16": "六年级",
                "21": "七年级", "22": "八年级", "23": "九年级"
            }
            grade_name = grade_names.get(grade_code, f"年级{grade_code}")
            print(f"  {grade_code} ({grade_name}): {count} 个学生")
        
        print(f"\n👥 未分配学生按年龄分组:")
        for age in sorted(unassigned_by_age.keys()):
            students_list = unassigned_by_age[age]
            print(f"  {age}岁 ({len(students_list)} 个):")
            for student_id, name, grade_code in students_list[:5]:  # 只显示前5个
                grade_names = {
                    "11": "一年级", "12": "二年级", "13": "三年级",
                    "14": "四年级", "15": "五年级", "16": "六年级"
                }
                grade_name = grade_names.get(grade_code, f"年级{grade_code}")
                print(f"    {name} → 应该在 {grade_code} ({grade_name})")
            if len(students_list) > 5:
                print(f"    ... 还有 {len(students_list) - 5} 个学生")
        
        return grade_distribution, unassigned_by_age
        
    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")
        return {}, {}
    finally:
        conn.close()

def check_existing_classes():
    """检查现有班级"""
    print("\n🏫 检查现有班级...")
    
    db_path = 'sports_teaching.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT class_code, class_name, grade_code, grade
            FROM classes 
            ORDER BY class_code
        """)
        classes = cursor.fetchall()
        
        existing_grades = set()
        for class_code, class_name, grade_code, grade in classes:
            existing_grades.add(grade_code)
            print(f"  {class_code}: {class_name} ({grade}) - 年级编号: {grade_code}")
        
        print(f"\n📈 现有年级: {sorted(existing_grades)}")
        return existing_grades
        
    except Exception as e:
        print(f"❌ 检查失败: {str(e)}")
        return set()
    finally:
        conn.close()

def create_missing_v1_classes(needed_grades, existing_grades):
    """创建缺失的V1编码班级"""
    print("\n🔧 创建缺失的V1编码班级...")
    
    missing_grades = needed_grades.keys() - existing_grades
    if not missing_grades:
        print("✅ 所有需要的年级班级都已存在")
        return 0
    
    print(f"📋 需要创建的年级: {sorted(missing_grades)}")
    
    db_path = 'sports_teaching.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        created_count = 0
        
        # 年级名称映射
        grade_names = {
            "11": "一年级", "12": "二年级", "13": "三年级",
            "14": "四年级", "15": "五年级", "16": "六年级",
            "21": "七年级", "22": "八年级", "23": "九年级",
            "31": "高一", "32": "高二", "33": "高三"
        }
        
        for grade_code in sorted(missing_grades):
            student_count = needed_grades[grade_code]
            grade_name = grade_names.get(grade_code, f"年级{grade_code}")
            
            print(f"\n📚 创建年级 {grade_code} ({grade_name}) 的班级，需要容纳 {student_count} 个学生")
            
            # 计算需要多少个班级（每班最多40人）
            classes_needed = (student_count + 39) // 40  # 向上取整
            classes_needed = max(1, classes_needed)  # 至少1个班
            
            print(f"  需要创建 {classes_needed} 个班级")
            
            # 解析年级编号
            segment = int(grade_code[0])  # 学段
            grade_level = int(grade_code[1])  # 年级级别
            
            # 创建班级
            for class_num in range(1, classes_needed + 1):
                # 生成V1编码: 学段 + 年级级别 + 0 + 校区(1=主校区) + 班级序号
                v1_class_code = f"{segment}{grade_level}01{class_num}"
                class_name = f"主校区{class_num}班"
                
                print(f"  创建班级: {v1_class_code} - {class_name}")
                
                try:
                    cursor.execute("""
                        INSERT INTO classes (
                            class_name, class_code, grade_code, grade, 
                            academic_year, status, max_student_count, 
                            current_student_count, start_date, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        class_name, v1_class_code, grade_code, grade_name,
                        "2024", "active", 40, 0, 
                        date(2024, 9, 1), datetime.now(), datetime.now()
                    ))
                    
                    created_count += 1
                    print(f"    ✅ 创建成功: {v1_class_code}")
                    
                except Exception as e:
                    print(f"    ❌ 创建失败: {str(e)}")
        
        # 提交事务
        conn.commit()
        
        print(f"\n🎉 班级创建完成:")
        print(f"  创建班级数: {created_count} 个")
        print(f"  涉及年级: {len(missing_grades)} 个")
        
        return created_count
        
    except Exception as e:
        print(f"❌ 创建过程失败: {str(e)}")
        conn.rollback()
        return 0
    finally:
        conn.close()

def assign_students_to_new_classes():
    """将学生分配到新创建的班级"""
    print("\n👥 将学生分配到班级...")
    
    db_path = 'sports_teaching.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 获取所有未分配的学生
        cursor.execute("""
            SELECT s.id, s.student_no, s.real_name
            FROM students s 
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
            ORDER BY s.student_no
        """)
        unassigned_students = cursor.fetchall()
        
        if not unassigned_students:
            print("✅ 所有学生都已分配班级")
            return 0
        
        print(f"📋 处理 {len(unassigned_students)} 个未分配学生...")
        
        assigned_count = 0
        
        for student_id, student_no, name in unassigned_students:
            if not student_no or not student_no.startswith('G'):
                continue
            
            try:
                # 从G格式学籍号提取年龄
                id_card = student_no[1:]
                birth_year = int(id_card[6:10])
                
                today = date.today()
                age = today.year - birth_year
                
                # 计算年级
                school_age = age - 6
                if 0 <= school_age <= 5:
                    grade_level = school_age + 1
                    grade_code = f"1{grade_level}"
                elif 6 <= school_age <= 8:
                    grade_level = school_age - 5
                    grade_code = f"2{grade_level}"
                else:
                    grade_code = "11"  # 默认一年级
                
                # 查找该年级的班级（按学生数量排序，优先分配到人数少的班级）
                cursor.execute("""
                    SELECT c.id, c.class_code, c.class_name, 
                           COUNT(scr.student_id) as student_count
                    FROM classes c
                    LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
                    WHERE c.grade_code = ?
                    GROUP BY c.id, c.class_code, c.class_name
                    ORDER BY student_count ASC, c.class_code ASC
                    LIMIT 1
                """, (grade_code,))
                
                class_result = cursor.fetchone()
                if not class_result:
                    print(f"  ⚠️  {name}: 没有找到年级 {grade_code} 的班级")
                    continue
                
                class_id, class_code, class_name, current_count = class_result
                
                # 创建学生-班级关联
                cursor.execute("""
                    INSERT INTO student_class_relations (
                        student_id, class_id, academic_year, status, 
                        is_current, join_date, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    student_id, class_id, "2024", "active",
                    1, date.today(), datetime.now(), datetime.now()
                ))
                
                print(f"  ✅ {name} → {class_name} (年龄{age}岁, 年级{grade_code})")
                assigned_count += 1
                
            except Exception as e:
                print(f"  ❌ {name}: 分配失败 - {str(e)}")
        
        # 提交事务
        conn.commit()
        
        print(f"\n🎉 学生分配完成:")
        print(f"  成功分配: {assigned_count} 个学生")
        
        # 验证结果
        cursor.execute("""
            SELECT COUNT(*) FROM students s 
            LEFT JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            WHERE scr.student_id IS NULL
        """)
        remaining_unassigned = cursor.fetchone()[0]
        print(f"  剩余未分配: {remaining_unassigned} 个学生")
        
        return assigned_count
        
    except Exception as e:
        print(f"❌ 分配过程失败: {str(e)}")
        conn.rollback()
        return 0
    finally:
        conn.close()

def main():
    """主函数"""
    print("🔧 创建缺失的V1编码班级并分配学生")
    print("=" * 50)
    
    # 1. 分析学生年龄和年级分布
    grade_distribution, unassigned_by_age = analyze_student_age_distribution()
    
    # 2. 检查现有班级
    existing_grades = check_existing_classes()
    
    # 3. 创建缺失的班级
    created_count = create_missing_v1_classes(grade_distribution, existing_grades)
    
    # 4. 分配学生到班级
    assigned_count = assign_students_to_new_classes()
    
    print("\n" + "=" * 50)
    print("📋 执行总结:")
    print(f"  创建班级: {created_count} 个")
    print(f"  分配学生: {assigned_count} 个")
    
    if assigned_count > 0:
        print("\n✅ 修复完成！学生管理界面现在应该正确显示年级和班级信息")
    else:
        print("\n⚠️  没有学生被分配，请检查数据")

if __name__ == "__main__":
    main()