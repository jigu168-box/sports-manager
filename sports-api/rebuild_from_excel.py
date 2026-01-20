#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从Excel文件重建班级和学生-班级关联

使用方法：
1. 将你的Excel文件放到 sports-api 目录下
2. 修改下面的 EXCEL_FILE 变量为你的文件名
3. 运行此脚本: python rebuild_from_excel.py
"""

import sys
import os
import pandas as pd
from datetime import date

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ============ 配置区域 ============
# 修改为你的Excel文件路径
EXCEL_FILE = "学生数据.xlsx"  # 请修改为实际文件名

# Excel中的列名映射（根据你的Excel调整）
COLUMN_MAPPING = {
    'student_no': '学籍号',      # 或 '全国学籍号'
    'class_code': '班级编号',    # 关键字段
    'class_name': '班级名称',    # 可选
    'grade_code': '年级编号',    # 可选
    'grade_name': '年级名称',    # 可选，或 '年级'
}
# ==================================

from database import get_db
from models import Student, Class, StudentClassRelation
from routes.v2.academic.students import create_or_get_class

def read_excel_data(file_path):
    """读取Excel文件"""
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        print(f"   当前目录: {os.getcwd()}")
        print(f"   目录内容: {os.listdir('.')}")
        return None
    
    try:
        df = pd.read_excel(file_path)
        print(f"✅ 成功读取Excel文件: {file_path}")
        print(f"   行数: {len(df)}")
        print(f"   列名: {list(df.columns)}")
        return df
    except Exception as e:
        print(f"❌ 读取Excel失败: {e}")
        return None

def find_column(df, possible_names):
    """在DataFrame中查找列名"""
    for name in possible_names:
        if name in df.columns:
            return name
    return None

def rebuild_classes_and_relations(df):
    """重建班级和关联"""
    db = next(get_db())
    
    # 查找列名
    student_no_col = find_column(df, ['学籍号', '全国学籍号', 'student_no'])
    class_code_col = find_column(df, ['班级编号', 'class_code'])
    class_name_col = find_column(df, ['班级名称', 'class_name'])
    grade_code_col = find_column(df, ['年级编号', 'grade_code'])
    grade_name_col = find_column(df, ['年级名称', '年级', 'grade_name'])
    
    print(f"\n列名映射:")
    print(f"  学籍号列: {student_no_col}")
    print(f"  班级编号列: {class_code_col}")
    print(f"  班级名称列: {class_name_col}")
    print(f"  年级编号列: {grade_code_col}")
    print(f"  年级名称列: {grade_name_col}")
    
    if not student_no_col:
        print("❌ 找不到学籍号列，无法继续")
        return
    
    if not class_code_col:
        print("❌ 找不到班级编号列，无法继续")
        print("   请确保Excel中有'班级编号'列")
        return
    
    # 统计
    created_classes = 0
    created_relations = 0
    skipped = 0
    errors = []
    
    # 收集班级信息
    class_info_map = {}  # class_code -> {class_name, grade_code, grade_name}
    
    print(f"\n开始处理 {len(df)} 条记录...")
    
    for index, row in df.iterrows():
        try:
            student_no = str(row[student_no_col]).strip() if pd.notna(row[student_no_col]) else None
            class_code = str(row[class_code_col]).strip() if pd.notna(row[class_code_col]) else None
            
            if not student_no or not class_code:
                skipped += 1
                continue
            
            # 收集班级信息
            if class_code not in class_info_map:
                class_info_map[class_code] = {
                    'class_name': str(row[class_name_col]).strip() if class_name_col and pd.notna(row.get(class_name_col)) else None,
                    'grade_code': str(row[grade_code_col]).strip() if grade_code_col and pd.notna(row.get(grade_code_col)) else None,
                    'grade_name': str(row[grade_name_col]).strip() if grade_name_col and pd.notna(row.get(grade_name_col)) else None,
                }
        except Exception as e:
            errors.append(f"行 {index+2}: {str(e)}")
    
    print(f"\n发现 {len(class_info_map)} 个不同的班级编号")
    
    # 创建班级
    print("\n创建班级...")
    class_id_map = {}  # class_code -> class_id
    
    for class_code, info in class_info_map.items():
        try:
            class_id = create_or_get_class(
                db,
                class_code,
                info.get('class_name'),
                info.get('grade_code'),
                info.get('grade_name')
            )
            if class_id:
                class_id_map[class_code] = class_id
                created_classes += 1
        except Exception as e:
            errors.append(f"创建班级 {class_code} 失败: {str(e)}")
    
    db.commit()
    print(f"✅ 创建/获取了 {created_classes} 个班级")
    
    # 建立学生-班级关联
    print("\n建立学生-班级关联...")
    
    for index, row in df.iterrows():
        try:
            student_no = str(row[student_no_col]).strip() if pd.notna(row[student_no_col]) else None
            class_code = str(row[class_code_col]).strip() if pd.notna(row[class_code_col]) else None
            
            if not student_no or not class_code:
                continue
            
            # 查找学生
            student = db.query(Student).filter(Student.student_no == student_no).first()
            if not student:
                continue
            
            # 获取班级ID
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
                continue
            
            # 动态获取当前系统学年
            from services.academic_year_service_simple import AcademicYearService
            academic_year_service = AcademicYearService(db)
            year_info = academic_year_service.get_current_academic_year()
            current_academic_year = year_info.get('current_academic_year', f"{date.today().year}-{date.today().year + 1}")
            
            # 创建关联
            relation = StudentClassRelation(
                student_id=student.id,
                class_id=class_id,
                academic_year=current_academic_year,  # 使用动态学年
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
            errors.append(f"行 {index+2} 关联失败: {str(e)}")
    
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
    
    db.commit()
    db.close()
    
    # 输出结果
    print("\n" + "=" * 50)
    print("重建完成!")
    print("=" * 50)
    print(f"  创建班级: {created_classes}")
    print(f"  创建关联: {created_relations}")
    print(f"  跳过记录: {skipped}")
    print(f"  错误数量: {len(errors)}")
    
    if errors:
        print("\n错误详情（前10个）:")
        for error in errors[:10]:
            print(f"  - {error}")

def show_excel_columns():
    """显示Excel文件的列名，帮助用户配置"""
    print("\n" + "=" * 50)
    print("查找Excel文件...")
    print("=" * 50)
    
    # 查找当前目录下的Excel文件
    excel_files = [f for f in os.listdir('.') if f.endswith(('.xlsx', '.xls'))]
    
    if not excel_files:
        print("❌ 当前目录下没有找到Excel文件")
        print(f"   当前目录: {os.getcwd()}")
        return
    
    print(f"找到 {len(excel_files)} 个Excel文件:")
    for f in excel_files:
        print(f"  - {f}")
    
    # 读取第一个Excel文件
    for excel_file in excel_files:
        print(f"\n读取文件: {excel_file}")
        try:
            df = pd.read_excel(excel_file)
            print(f"  列名: {list(df.columns)}")
            print(f"  行数: {len(df)}")
            
            # 显示前3行数据
            print(f"  前3行数据:")
            for i, row in df.head(3).iterrows():
                print(f"    {i+1}: {dict(row)}")
        except Exception as e:
            print(f"  ❌ 读取失败: {e}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='从Excel重建班级和关联')
    parser.add_argument('--show', action='store_true', help='显示Excel文件列名')
    parser.add_argument('--file', type=str, help='指定Excel文件路径')
    
    args = parser.parse_args()
    
    if args.show:
        show_excel_columns()
    elif args.file:
        df = read_excel_data(args.file)
        if df is not None:
            rebuild_classes_and_relations(df)
    else:
        print("用法:")
        print("  python rebuild_from_excel.py --show          # 显示Excel文件列名")
        print("  python rebuild_from_excel.py --file 文件名   # 从指定文件重建")
        print("")
        show_excel_columns()
