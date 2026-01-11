#!/usr/bin/env python3
"""
测试年级显示修复
验证智能导入后年级显示为"一年级"而不是"11"
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.utils.class_auto_import import ClassAutoImporter
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def test_grade_conversion():
    """测试年级转换功能"""
    print("=== 测试年级转换功能 ===")
    
    # 创建测试数据库连接
    engine = create_engine("sqlite:///test_grade.db")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 创建导入器实例
        importer = ClassAutoImporter(db)
        
        # 测试不同格式的年级数据
        test_students = [
            {"grade": "11", "class_name": "11011", "name": "学生1"},  # 编码格式
            {"grade": "1", "class_name": "一年级1班", "name": "学生2"},   # 数字格式
            {"grade": "一年级", "class_name": "一年级2班", "name": "学生3"}, # 中文格式
            {"年级": "12", "班级": "12011", "name": "学生4"},           # 编码格式
            {"年级": "2", "班级": "二年级1班", "name": "学生5"},          # 数字格式
        ]
        
        print("测试年级提取和转换:")
        for i, student in enumerate(test_students, 1):
            grade = importer._extract_grade(student)
            class_name = importer._extract_class_name(student)
            print(f"学生{i}: 原始数据={student.get('grade') or student.get('年级')}, 转换后年级={grade}, 班级={class_name}")
        
        # 测试班级信息提取
        print("\n=== 测试班级信息提取 ===")
        class_info_list = importer.extract_class_info_from_students(test_students)
        
        for info in class_info_list:
            print(f"年级: {info['grade']}, 班级: {info['class_name']}, 年级级别: {info['grade_level']}")
        
        print("\n✅ 年级转换测试完成!")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def test_grade_code_conversion():
    """测试年级编码转换"""
    print("\n=== 测试年级编码转换 ===")
    
    # 创建测试数据库连接
    engine = create_engine("sqlite:///test_grade.db")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        importer = ClassAutoImporter(db)
        
        # 测试编码转换
        test_codes = ["11", "12", "13", "21", "22", "31"]
        print("编码转换测试:")
        for code in test_codes:
            name = importer._convert_grade_code_to_name(code)
            print(f"编码 {code} -> {name}")
        
        # 测试数字转换
        test_numbers = ["1", "2", "3", "7", "8", "10"]
        print("\n数字转换测试:")
        for num in test_numbers:
            name = importer._convert_grade_number_to_name(num)
            print(f"数字 {num} -> {name}")
        
        print("\n✅ 编码转换测试完成!")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_grade_conversion()
    test_grade_code_conversion()