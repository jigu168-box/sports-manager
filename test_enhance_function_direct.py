#!/usr/bin/env python3
"""
直接测试enhance_student_response函数
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def test_enhance_function():
    """测试enhance_student_response函数"""
    print("=" * 60)
    print("直接测试enhance_student_response函数")
    print("=" * 60)
    
    try:
        from database import get_db
        from models import Student, Class, StudentClassRelation
        from routes.v2.academic.students import enhance_student_response
        
        # 获取数据库连接
        db_gen = get_db()
        db = next(db_gen)
        
        # 1. 查找所有学生
        print("1. 查找所有学生")
        print("-" * 40)
        
        students = db.query(Student).all()
        print(f"数据库中的学生 ({len(students)} 个):")
        
        for student in students:
            print(f"\n学生: {student.real_name} (ID: {student.id}, 学籍号: {student.student_no})")
            
            # 2. 测试enhance_student_response
            print("  测试enhance_student_response:")
            
            enhanced = enhance_student_response(db, student)
            
            print(f"    - 姓名: {enhanced.get('name', 'None')}")
            print(f"    - 学籍号: {enhanced.get('student_no', 'None')}")
            print(f"    - 班级ID: {enhanced.get('class_id', 'None')}")
            print(f"    - 班级名称: {enhanced.get('class_name', 'None')}")
            print(f"    - 班级编号: {enhanced.get('class_code', 'None')}")
            print(f"    - 年级: {enhanced.get('grade', 'None')}")
            print(f"    - 年级编号: {enhanced.get('grade_code', 'None')}")
            
            # 3. 手动查询学生-班级关联
            print("  手动查询学生-班级关联:")
            
            current_relation = db.query(StudentClassRelation).join(Class).filter(
                StudentClassRelation.student_id == student.id,
                StudentClassRelation.is_current == 1
            ).first()
            
            if current_relation:
                print(f"    - 找到关联: 学生ID={current_relation.student_id}, 班级ID={current_relation.class_id}")
                
                class_obj = db.query(Class).filter(Class.id == current_relation.class_id).first()
                if class_obj:
                    print(f"    - 班级信息: {class_obj.class_name} (编号: {class_obj.class_code})")
                    print(f"    - 年级信息: {class_obj.grade} (编号: {class_obj.grade_code})")
                else:
                    print(f"    - ❌ 未找到班级ID为 {current_relation.class_id} 的班级")
            else:
                print(f"    - ❌ 未找到学生的当前班级关联")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_enhance_function()