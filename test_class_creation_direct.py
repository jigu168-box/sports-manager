#!/usr/bin/env python3
"""
直接测试班级创建函数
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_class_creation_direct():
    """直接测试班级创建函数"""
    print("🔧 直接测试班级创建函数...")
    
    try:
        from backend.database import get_db, engine
        from backend.models import Class, Student, StudentClassRelation
        from sqlalchemy.orm import sessionmaker
        from datetime import date
        
        # 创建数据库会话
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # 测试V1编码解析器
        print("1. 测试V1编码解析器...")
        from backend.import_service_corrected import StudentNumberParser
        
        parser = StudentNumberParser()
        test_student_no = "11011"
        result = parser.parse_student_number(test_student_no)
        
        print(f"   学籍号: {test_student_no}")
        print(f"   解析结果: {result.is_valid}")
        if result.is_valid:
            print(f"   格式类型: {result.format_type.value}")
            print(f"   年级代码: {result.grade_code}")
            print(f"   班级号: {result.class_number}")
            print(f"   校区代码: {result.campus_code}")
            
            # 生成班级名称
            if result.format_type.value == "v1_class_code":
                class_name = parser.generate_class_name(
                    result.grade_code, 
                    result.class_number, 
                    result.campus_code
                )
            else:
                class_name = parser.generate_class_name(
                    result.grade_code, 
                    result.class_number
                )
            
            print(f"   生成班级名称: {class_name}")
        else:
            print(f"   解析错误: {result.error_message}")
            return False
        
        # 测试班级创建
        print("\n2. 测试班级创建...")
        
        # 生成班级编码和名称
        class_code = test_student_no[:5]  # 前5位作为班级编码
        grade_info = parser.get_grade_info(result.grade_code)
        
        # 检查班级是否已存在
        existing_class = db.query(Class).filter(Class.class_code == class_code).first()
        if existing_class:
            print(f"   班级已存在: {existing_class.class_name} (ID: {existing_class.id})")
            class_id = existing_class.id
        else:
            # 创建新班级
            new_class = Class(
                class_name=class_name,
                class_code=class_code,
                grade_code=result.grade_code,
                grade=grade_info['grade'] if grade_info else f"年级{result.grade_code}",
                academic_year="2024",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
            
            db.add(new_class)
            db.commit()
            
            print(f"   创建新班级: {class_name} (编码: {class_code}, ID: {new_class.id})")
            class_id = new_class.id
        
        # 测试学生创建
        print("\n3. 测试学生创建...")
        
        # 检查学生是否已存在
        existing_student = db.query(Student).filter(Student.student_no == test_student_no).first()
        if existing_student:
            print(f"   学生已存在: {existing_student.real_name} (ID: {existing_student.id})")
            student_id = existing_student.id
        else:
            # 创建新学生
            new_student = Student(
                student_no=test_student_no,
                real_name="直接测试学生",
                gender="male",
                ethnicity="汉族",
                status="active",
                enrollment_date=date(2024, 9, 1)
            )
            
            db.add(new_student)
            db.commit()
            
            print(f"   创建新学生: {new_student.real_name} (ID: {new_student.id})")
            student_id = new_student.id
        
        # 测试学生-班级关联
        print("\n4. 测试学生-班级关联...")
        
        # 检查关联是否已存在
        existing_relation = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.class_id == class_id,
            StudentClassRelation.is_current == 1
        ).first()
        
        if existing_relation:
            print(f"   关联已存在: 学生ID {student_id} -> 班级ID {class_id}")
        else:
            # 创建新关联
            new_relation = StudentClassRelation(
                student_id=student_id,
                class_id=class_id,
                academic_year="2024",
                status='active',
                is_current=1,
                join_date=date(2024, 9, 1)
            )
            
            db.add(new_relation)
            db.commit()
            
            print(f"   创建新关联: 学生ID {student_id} -> 班级ID {class_id}")
        
        # 验证结果
        print("\n5. 验证结果...")
        
        # 查询学生信息（包含班级）
        student_with_class = db.query(Student).join(
            StudentClassRelation, Student.id == StudentClassRelation.student_id
        ).join(
            Class, StudentClassRelation.class_id == Class.id
        ).filter(
            Student.id == student_id,
            StudentClassRelation.is_current == 1
        ).first()
        
        if student_with_class:
            # 获取班级信息
            relation = db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id == student_id,
                StudentClassRelation.is_current == 1
            ).first()
            
            if relation:
                class_obj = db.query(Class).filter(Class.id == relation.class_id).first()
                print(f"   ✅ 验证成功:")
                print(f"     - 学生: {student_with_class.real_name}")
                print(f"     - 学籍号: {student_with_class.student_no}")
                print(f"     - 班级: {class_obj.class_name}")
                print(f"     - 年级: {class_obj.grade}")
                print(f"     - 班级编码: {class_obj.class_code}")
                
                db.close()
                return True
            else:
                print(f"   ❌ 找不到学生-班级关联")
        else:
            print(f"   ❌ 找不到学生班级信息")
        
        db.close()
        return False
        
    except Exception as e:
        print(f"❌ 直接测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("班级创建功能直接测试")
    print("=" * 60)
    
    success = test_class_creation_direct()
    
    print("\n" + "=" * 60)
    print("测试结果:")
    print("=" * 60)
    
    if success:
        print("🎉 班级创建功能直接测试通过！")
        print("✅ V1编码解析正常")
        print("✅ 班级创建正常")
        print("✅ 学生创建正常")
        print("✅ 学生-班级关联正常")
    else:
        print("❌ 班级创建功能直接测试失败")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)