#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从年级+班级名称重建班级和学生-班级关联

适用于Excel中没有班级编号，但有年级名称和班级名称的情况
"""

import sys
import os
import pandas as pd
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db
from models import Student, Class, StudentClassRelation

def generate_class_code(grade_name, class_name):
    """
    根据年级名称和班级名称生成V1编码格式的班级编号
    
    年级名称: "1年级", "2年级", ... "6年级"
    班级名称: "1班", "2班", "3班", "4班"
    
    V1编码格式: X-X-0-X-X (学段-年级-分隔符-校区-班级)
    小学: 11011 = 小学一年级主校区1班
    """
    # 提取年级数字
    grade_num = None
    if '年级' in str(grade_name):
        # "1年级" -> 1
        import re
        match = re.search(r'(\d+)', str(grade_name))
        if match:
            grade_num = int(match.group(1))
    
    # 提取班级数字
    class_num = None
    if '班' in str(class_name):
        import re
        match = re.search(r'(\d+)', str(class_name))
        if match:
            class_num = int(match.group(1))
    
    if grade_num is None or class_num is None:
        return None
    
    # 生成班级编号 (假设都是小学，主校区)
    # 学段=1(小学), 年级=grade_num, 分隔符=0, 校区=1(主校区), 班级=class_num
    segment = 1  # 小学
    campus = 1   # 主校区
    
    class_code = f"{segment}{grade_num}0{campus}{class_num}"
    return class_code

def generate_grade_code(grade_name):
    """根据年级名称生成年级编号"""
    import re
    match = re.search(r'(\d+)', str(grade_name))
    if match:
        grade_num = int(match.group(1))
        return f"1{grade_num}"  # 小学: 11, 12, 13, 14, 15, 16
    return None

def generate_class_name_standard(class_name):
    """标准化班级名称"""
    import re
    match = re.search(r'(\d+)', str(class_name))
    if match:
        class_num = int(match.group(1))
        return f"主校区{class_num}班"
    return str(class_name)

def generate_grade_name_standard(grade_name):
    """标准化年级名称"""
    grade_map = {
        '1': '一年级', '2': '二年级', '3': '三年级',
        '4': '四年级', '5': '五年级', '6': '六年级'
    }
    import re
    match = re.search(r'(\d+)', str(grade_name))
    if match:
        return grade_map.get(match.group(1), grade_name)
    return str(grade_name)

def rebuild_classes_and_relations():
    """从Excel重建班级和关联"""
    
    # 读取Excel文件
    file_path = '国家学生体质健康标准/2025年11月更新的学生信息.xls'
    
    print(f"读取文件: {file_path}")
    df = pd.read_excel(file_path)
    print(f"行数: {len(df)}")
    print(f"列名: {list(df.columns)}")
    
    db = next(get_db())
    
    # 统计
    created_classes = 0
    created_relations = 0
    updated_relations = 0
    errors = []
    
    # 收集班级信息
    class_info_map = {}  # class_code -> {class_name, grade_code, grade_name}
    
    print("\n分析班级信息...")
    
    for index, row in df.iterrows():
        grade_name = row.get('年级')
        class_name = row.get('班级')
        
        if pd.isna(grade_name) or pd.isna(class_name):
            continue
        
        class_code = generate_class_code(grade_name, class_name)
        if class_code and class_code not in class_info_map:
            class_info_map[class_code] = {
                'class_name': generate_class_name_standard(class_name),
                'grade_code': generate_grade_code(grade_name),
                'grade_name': generate_grade_name_standard(grade_name),
                'original_grade': grade_name,
                'original_class': class_name
            }
    
    print(f"\n发现 {len(class_info_map)} 个不同的班级:")
    for code, info in sorted(class_info_map.items()):
        print(f"  {code}: {info['grade_name']} {info['class_name']} (原: {info['original_grade']} {info['original_class']})")
    
    # 创建班级
    print("\n创建班级...")
    class_id_map = {}  # class_code -> class_id
    
    for class_code, info in class_info_map.items():
        try:
            # 检查班级是否已存在
            existing = db.query(Class).filter(Class.class_code == class_code).first()
            if existing:
                class_id_map[class_code] = existing.id
                print(f"  已存在: {class_code} -> ID {existing.id}")
                continue
            
            # 创建新班级
            new_class = Class(
                class_name=info['class_name'],
                class_code=class_code,
                grade_code=info['grade_code'],
                grade=info['grade_name'],
                academic_year="2025-2026",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2025, 9, 1)
            )
            db.add(new_class)
            db.flush()
            
            class_id_map[class_code] = new_class.id
            created_classes += 1
            print(f"  创建: {class_code} ({info['grade_name']} {info['class_name']}) -> ID {new_class.id}")
            
        except Exception as e:
            errors.append(f"创建班级 {class_code} 失败: {str(e)}")
    
    db.commit()
    print(f"\n✅ 创建了 {created_classes} 个新班级")
    
    # 建立学生-班级关联
    print("\n建立学生-班级关联...")
    
    # 构建学籍号到班级编号的映射
    student_class_map = {}  # student_no -> class_code
    for index, row in df.iterrows():
        student_no = row.get('全国学籍号')
        grade_name = row.get('年级')
        class_name = row.get('班级')
        
        if pd.isna(student_no) or pd.isna(grade_name) or pd.isna(class_name):
            continue
        
        student_no = str(student_no).strip()
        class_code = generate_class_code(grade_name, class_name)
        if class_code:
            student_class_map[student_no] = class_code
    
    print(f"  Excel中有 {len(student_class_map)} 个学生的班级信息")
    
    # 遍历数据库中的学生，建立关联
    students = db.query(Student).all()
    print(f"  数据库中有 {len(students)} 个学生")
    
    for student in students:
        try:
            student_no = student.student_no
            if not student_no:
                continue
            
            class_code = student_class_map.get(student_no)
            if not class_code:
                continue
            
            class_id = class_id_map.get(class_code)
            if not class_id:
                continue
            
            # 检查关联是否已存在
            existing = db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id == student.id,
                StudentClassRelation.class_id == class_id,
                StudentClassRelation.is_current == 1
            ).first()
            
            if existing:
                updated_relations += 1
                continue
            
            # 先将该学生的其他关联设为非当前
            db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id == student.id,
                StudentClassRelation.is_current == 1
            ).update({'is_current': 0})
            
            # 创建新关联
            relation = StudentClassRelation(
                student_id=student.id,
                class_id=class_id,
                academic_year="2025-2026",
                status='active',
                is_current=1,
                join_date=date.today()
            )
            db.add(relation)
            created_relations += 1
            
            if created_relations % 100 == 0:
                db.commit()
                print(f"  已创建 {created_relations} 个关联...")
                
        except Exception as e:
            errors.append(f"学生 {student.student_no} 关联失败: {str(e)}")
    
    db.commit()
    
    # 更新班级学生数量
    print("\n更新班级学生数量...")
    for class_code, class_id in class_id_map.items():
        count = db.query(StudentClassRelation).filter(
            StudentClassRelation.class_id == class_id,
            StudentClassRelation.is_current == 1
        ).count()
        
        class_obj = db.query(Class).filter(Class.id == class_id).first()
        if class_obj:
            class_obj.current_student_count = count
            print(f"  {class_obj.class_name}: {count} 人")
    
    db.commit()
    db.close()
    
    # 输出结果
    print("\n" + "=" * 50)
    print("重建完成!")
    print("=" * 50)
    print(f"  创建班级: {created_classes}")
    print(f"  创建关联: {created_relations}")
    print(f"  已有关联: {updated_relations}")
    print(f"  错误数量: {len(errors)}")
    
    if errors:
        print("\n错误详情（前10个）:")
        for error in errors[:10]:
            print(f"  - {error}")

if __name__ == "__main__":
    rebuild_classes_and_relations()
