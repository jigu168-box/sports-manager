#!/usr/bin/env python3
"""
简单测试年级修复效果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.utils.class_auto_import import ClassAutoImporter
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def test_grade_fix():
    """测试年级修复效果"""
    print("=== 测试年级修复效果 ===")
    
    # 创建测试数据库连接
    engine = create_engine("sqlite:///sports_teaching.db")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 创建导入器实例
        importer = ClassAutoImporter(db)
        
        # 测试智能导入场景
        test_students = [
            {"student_id": "TEST001", "name": "测试学生1", "grade": "11", "class_name": "11011"},
            {"student_id": "TEST002", "name": "测试学生2", "grade": "1", "class_name": "一年级1班"},
            {"student_id": "TEST003", "name": "测试学生3", "grade": "一年级", "class_name": "一年级2班"},
        ]
        
        print("测试学生数据:")
        for student in test_students:
            print(f"- {student['name']}: 年级={student['grade']}, 班级={student['class_name']}")
        
        # 提取班级信息
        class_info_list = importer.extract_class_info_from_students(test_students)
        
        print("\n提取的班级信息:")
        for info in class_info_list:
            print(f"- 年级: {info['grade']}, 班级: {info['class_name']}, 年级级别: {info['grade_level']}")
        
        # 验证年级转换
        print("\n年级转换验证:")
        for student in test_students:
            original_grade = student['grade']
            converted_grade = importer._extract_grade(student)
            print(f"- 原始: {original_grade} -> 转换后: {converted_grade}")
            
            if converted_grade and "年级" in converted_grade:
                print("  ✅ 年级转换正确")
            else:
                print("  ❌ 年级转换可能有问题")
        
        print("\n✅ 年级修复测试完成!")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_grade_fix()