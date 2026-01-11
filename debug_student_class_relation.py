#!/usr/bin/env python3
"""
调试学生-班级关联
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def debug_student_class_relation():
    """调试学生-班级关联"""
    print("=" * 60)
    print("调试学生-班级关联")
    print("=" * 60)
    
    try:
        # 导入数据库相关模块
        from database import get_db
        from models import Student, Class, StudentClassRelation
        from sqlalchemy.orm import Session
        
        # 获取数据库连接
        db_gen = get_db()
        db = next(db_gen)
        
        # 1. 查询所有学生
        print("1. 查询所有学生")
        print("-" * 30)
        
        students = db.query(Student).all()
        print(f"学生总数: {len(students)}")
        
        for student in students:
            print(f"  - ID: {student.id}, 姓名: {student.real_name}, 学籍号: {student.student_no}")
        
        # 2. 查询所有班级
        print(f"\n2. 查询所有班级")
        print("-" * 30)
        
        classes = db.query(Class).all()
        print(f"班级总数: {len(classes)}")
        
        for cls in classes:
            print(f"  - ID: {cls.id}, 班级名称: {cls.class_name}, 班级编号: {cls.class_code}")
        
        # 3. 查询所有学生-班级关联
        print(f"\n3. 查询所有学生-班级关联")
        print("-" * 30)
        
        relations = db.query(StudentClassRelation).all()
        print(f"关联总数: {len(relations)}")
        
        for relation in relations:
            print(f"  - 学生ID: {relation.student_id}, 班级ID: {relation.class_id}, 当前: {relation.is_current}")
        
        # 4. 查询具体的学生-班级关联详情
        print(f"\n4. 查询学生-班级关联详情")
        print("-" * 30)
        
        # 使用JOIN查询
        from sqlalchemy import and_
        
        student_class_info = db.query(
            Student.real_name,
            Student.student_no,
            Class.class_name,
            Class.class_code,
            StudentClassRelation.is_current
        ).join(
            StudentClassRelation, Student.id == StudentClassRelation.student_id
        ).join(
            Class, StudentClassRelation.class_id == Class.id
        ).filter(
            StudentClassRelation.is_current == 1
        ).all()
        
        print(f"当前有效关联: {len(student_class_info)}")
        
        for info in student_class_info:
            print(f"  - 学生: {info.real_name} ({info.student_no})")
            print(f"    班级: {info.class_name} ({info.class_code})")
            print(f"    当前: {info.is_current}")
        
        # 5. 检查特定学生的关联
        print(f"\n5. 检查特定学生的关联")
        print("-" * 30)
        
        target_student_no = "11011"
        target_student = db.query(Student).filter(Student.student_no == target_student_no).first()
        
        if target_student:
            print(f"目标学生: {target_student.real_name} (ID: {target_student.id})")
            
            # 查询该学生的所有关联
            student_relations = db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id == target_student.id
            ).all()
            
            print(f"该学生的关联数: {len(student_relations)}")
            
            for relation in student_relations:
                cls = db.query(Class).filter(Class.id == relation.class_id).first()
                print(f"  - 班级: {cls.class_name if cls else 'Unknown'} (ID: {relation.class_id})")
                print(f"    当前: {relation.is_current}, 状态: {relation.status}")
        else:
            print(f"未找到学籍号为 {target_student_no} 的学生")
        
        # 6. 测试显示服务
        print(f"\n6. 测试显示服务")
        print("-" * 30)
        
        try:
            from display_service import DisplayService
            
            display_service = DisplayService()
            
            if target_student:
                enhanced_student = display_service.enhance_student_response(db, target_student)
                
                print(f"显示服务增强结果:")
                print(f"  - 姓名: {enhanced_student.get('name', 'Unknown')}")
                print(f"  - 学籍号: {enhanced_student.get('student_no', 'Unknown')}")
                print(f"  - 班级名称: {enhanced_student.get('class_name', 'None')}")
                print(f"  - 年级: {enhanced_student.get('grade', 'None')}")
                print(f"  - 班级编号: {enhanced_student.get('class_code', 'None')}")
                print(f"  - 年级编号: {enhanced_student.get('grade_code', 'None')}")
        
        except Exception as e:
            print(f"显示服务测试失败: {e}")
            import traceback
            traceback.print_exc()
        
        db.close()
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_student_class_relation()