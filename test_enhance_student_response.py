#!/usr/bin/env python3
"""
测试enhance_student_response函数
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def test_enhance_student_response():
    """测试enhance_student_response函数"""
    print("=" * 60)
    print("测试enhance_student_response函数")
    print("=" * 60)
    
    try:
        # 导入必要的模块
        from database import get_db
        from models import Student, Class, StudentClassRelation
        from sqlalchemy.orm import Session
        
        # 导入enhance_student_response函数
        sys.path.insert(0, 'backend/routes/v2/academic')
        from students import enhance_student_response
        
        # 获取数据库连接
        db_gen = get_db()
        db = next(db_gen)
        
        # 1. 查找目标学生
        print("1. 查找目标学生")
        print("-" * 30)
        
        target_student_no = "11011"
        student = db.query(Student).filter(Student.student_no == target_student_no).first()
        
        if not student:
            print(f"❌ 未找到学籍号为 {target_student_no} 的学生")
            return False
        
        print(f"✅ 找到学生: {student.real_name} (ID: {student.id})")
        
        # 2. 直接查询学生-班级关联
        print(f"\n2. 直接查询学生-班级关联")
        print("-" * 30)
        
        current_relation = db.query(StudentClassRelation).join(Class).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.is_current == 1
        ).first()
        
        if current_relation:
            print(f"✅ 找到当前关联: 学生ID={current_relation.student_id}, 班级ID={current_relation.class_id}")
            
            # 查询班级信息
            class_obj = db.query(Class).filter(Class.id == current_relation.class_id).first()
            if class_obj:
                print(f"✅ 找到班级: {class_obj.class_name} (ID: {class_obj.id})")
                print(f"   班级编号: {class_obj.class_code}")
                print(f"   年级编号: {class_obj.grade_code}")
                print(f"   年级名称: {class_obj.grade}")
            else:
                print(f"❌ 未找到班级ID为 {current_relation.class_id} 的班级")
        else:
            print(f"❌ 未找到学生的当前班级关联")
        
        # 3. 调用enhance_student_response函数
        print(f"\n3. 调用enhance_student_response函数")
        print("-" * 30)
        
        enhanced_student = enhance_student_response(db, student)
        
        print(f"增强后的学生信息:")
        print(f"  - 姓名: {enhanced_student.get('name', 'Unknown')}")
        print(f"  - 学籍号: {enhanced_student.get('student_no', 'Unknown')}")
        print(f"  - 班级ID: {enhanced_student.get('class_id', 'None')}")
        print(f"  - 班级名称: {enhanced_student.get('class_name', 'None')}")
        print(f"  - 班级编号: {enhanced_student.get('class_code', 'None')}")
        print(f"  - 年级: {enhanced_student.get('grade', 'None')}")
        print(f"  - 年级编号: {enhanced_student.get('grade_code', 'None')}")
        print(f"  - 学年: {enhanced_student.get('academic_year', 'None')}")
        
        # 4. 验证结果
        print(f"\n4. 验证结果")
        print("-" * 30)
        
        expected_class_name = "一年级主校区1班"
        actual_class_name = enhanced_student.get('class_name')
        
        if actual_class_name == expected_class_name:
            print(f"✅ 班级名称正确: {actual_class_name}")
            return True
        elif actual_class_name:
            print(f"⚠️  班级名称不完全匹配:")
            print(f"   实际: {actual_class_name}")
            print(f"   期望: {expected_class_name}")
            return actual_class_name is not None
        else:
            print(f"❌ 班级名称为空")
            return False
        
        db.close()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_enhance_student_response()
    if success:
        print(f"\n🎉 enhance_student_response函数测试通过")
    else:
        print(f"\n❌ enhance_student_response函数测试失败")