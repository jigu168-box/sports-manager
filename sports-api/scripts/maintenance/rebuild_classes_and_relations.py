#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
重建班级和学生-班级关联

问题分析：
1. 学生数据已导入（816个）
2. 但班级没有创建，关联没有建立
3. 原因：导入时前端发送的数据可能没有包含班级编号字段

解决方案：
1. 从学生的学籍号中提取班级信息（如果有规律）
2. 或者需要用户重新导入，确保映射了班级编号字段
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db
from models import Student, Class, StudentClassRelation
from sqlalchemy import text
from datetime import date

def analyze_student_data():
    """分析学生数据，找出班级信息"""
    db = next(get_db())
    
    print("=" * 60)
    print("分析学生数据")
    print("=" * 60)
    
    # 获取所有学生
    students = db.query(Student).all()
    print(f"\n学生总数: {len(students)}")
    
    # 分析学籍号格式
    print("\n学籍号格式分析（前10个）:")
    for i, student in enumerate(students[:10]):
        print(f"  {i+1}. {student.real_name}: {student.student_no}")
    
    # 检查是否有其他字段包含班级信息
    print("\n检查学生表中的所有字段:")
    if students:
        student = students[0]
        for attr in dir(student):
            if not attr.startswith('_'):
                try:
                    value = getattr(student, attr)
                    if not callable(value):
                        print(f"  {attr}: {value}")
                except:
                    pass
    
    db.close()

def rebuild_from_excel_mapping():
    """
    如果用户的Excel中有班级编号，需要重新导入
    这里提供一个手动重建的方案
    """
    print("\n" + "=" * 60)
    print("重建方案")
    print("=" * 60)
    
    print("""
问题诊断：
-----------
导入时班级没有创建，可能的原因：
1. 前端字段映射时，"班级编号"字段没有被正确映射
2. Excel中的列名与系统预期不匹配

解决方案：
-----------
方案1: 重新导入（推荐）
  1. 确保Excel中有"班级编号"列（如11011, 11012等）
  2. 在导入界面的字段映射步骤，确认"班级编号"已正确映射
  3. 确保"自动创建班级"选项已勾选
  4. 重新执行导入

方案2: 手动创建班级和关联
  如果知道学生的班级分配规则，可以运行脚本手动创建

方案3: 检查导入日志
  查看后端日志，确认导入时收到的数据格式
""")

def check_import_data_format():
    """检查导入数据格式"""
    print("\n" + "=" * 60)
    print("检查前端发送的数据格式")
    print("=" * 60)
    
    print("""
前端 SmartImportExport.jsx 中的字段映射：
-----------------------------------------
前端key -> 后端字段名（中文）

'name': '姓名'
'gender': '性别'
'birthDate': '出生日期'
'gradeCode': '年级编号'      <-- 需要映射
'classCode': '班级编号'      <-- 关键字段，需要映射
'grade': '年级名称'
'className': '班级名称'
'studentId': '学籍号'
'educationId': '教育ID'
'ethnicity': '民族'
'homeAddress': '家庭住址'
'origin': '学生来源'

后端 format_student_data_fast 支持的字段名：
--------------------------------------------
('class_code', ['class_code', '班级编号'])
('grade_code', ['grade_code', '年级编号'])
('class_name', ['class_name', '班级名称'])
('grade_name', ['grade_name', '年级名称', '年级'])

检查要点：
---------
1. Excel中是否有"班级编号"列？
2. 导入时是否将该列映射到了"班级编号"字段？
3. 如果Excel列名不是"班级编号"，需要手动选择映射
""")

if __name__ == "__main__":
    analyze_student_data()
    check_import_data_format()
    rebuild_from_excel_mapping()
