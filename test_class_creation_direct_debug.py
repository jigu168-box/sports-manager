#!/usr/bin/env python3
"""
直接测试班级创建
"""

import sys
import os
from datetime import date

# 添加backend路径
sys.path.insert(0, 'backend')

def test_class_creation_direct():
    """直接测试班级创建"""
    print("=" * 60)
    print("直接测试班级创建")
    print("=" * 60)
    
    try:
        from database import get_db
        from models import Class, StatusEnum
        
        # 获取数据库连接
        db_gen = get_db()
        db = next(db_gen)
        
        print("1. 测试班级创建")
        print("-" * 40)
        
        # 创建测试班级
        test_class = Class(
            class_name="测试主校区1班",
            class_code="99999",
            grade_code="99",
            grade="测试年级",
            academic_year="2024",
            status=StatusEnum.active,
            max_student_count=50,
            current_student_count=0,
            start_date=date(2024, 9, 1)
        )
        
        print(f"创建班级对象:")
        print(f"  - class_name: {test_class.class_name}")
        print(f"  - class_code: {test_class.class_code}")
        print(f"  - grade_code: {test_class.grade_code}")
        print(f"  - grade: {test_class.grade}")
        print(f"  - academic_year: {test_class.academic_year}")
        print(f"  - status: {test_class.status}")
        print(f"  - start_date: {test_class.start_date}")
        
        # 添加到数据库
        db.add(test_class)
        db.flush()  # 获取ID但不提交
        
        print(f"✅ 班级创建成功，ID: {test_class.id}")
        
        # 查询验证
        created_class = db.query(Class).filter(Class.id == test_class.id).first()
        if created_class:
            print(f"✅ 班级查询成功: {created_class.class_name}")
        else:
            print(f"❌ 班级查询失败")
        
        # 回滚测试数据
        db.rollback()
        print("✅ 测试数据已回滚")
        
        print("\n2. 测试V1编码班级创建")
        print("-" * 40)
        
        # 导入V1编码解析器
        from import_service import StudentNumberParser
        
        parser = StudentNumberParser()
        student_no = "11011"
        
        # 解析学籍号
        result = parser.parse_student_number(student_no)
        
        if result.is_valid:
            print(f"V1编码解析成功:")
            print(f"  - 学籍号: {student_no}")
            print(f"  - 年级编号: {result.grade_code}")
            print(f"  - 学段: {result.segment}")
            print(f"  - 年级: {result.grade_level}")
            print(f"  - 校区: {result.campus_name}")
            print(f"  - 班级序号: {result.class_number}")
            
            # 生成班级信息
            class_code = student_no
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level,
                result.campus_name,
                result.class_number
            )
            
            # 获取年级名称
            segment_info = parser.SEGMENT_MAP[result.segment]
            grade_name = segment_info["grades"][result.grade_level]
            
            print(f"\n生成的班级信息:")
            print(f"  - 班级编号: {class_code}")
            print(f"  - 班级名称: {class_name}")
            print(f"  - 年级名称: {grade_name}")
            
            # 创建V1班级
            v1_class = Class(
                class_name=class_name,
                class_code=class_code,
                grade_code=result.grade_code,
                grade=grade_name,
                academic_year="2024",
                status=StatusEnum.active,
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
            
            # 添加到数据库
            db.add(v1_class)
            db.flush()
            
            print(f"✅ V1班级创建成功，ID: {v1_class.id}")
            
            # 查询验证
            created_v1_class = db.query(Class).filter(Class.id == v1_class.id).first()
            if created_v1_class:
                print(f"✅ V1班级查询成功: {created_v1_class.class_name}")
                print(f"   班级编号: {created_v1_class.class_code}")
                print(f"   年级编号: {created_v1_class.grade_code}")
                print(f"   年级名称: {created_v1_class.grade}")
            else:
                print(f"❌ V1班级查询失败")
            
            # 提交测试（可选）
            db.commit()
            print("✅ V1班级已提交到数据库")
            
        else:
            print(f"❌ V1编码解析失败: {result.error_message}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ 班级创建测试失败: {e}")
        import traceback
        traceback.print_exc()
        try:
            db.rollback()
            db.close()
        except:
            pass
        return False

if __name__ == "__main__":
    success = test_class_creation_direct()
    if success:
        print(f"\n🎉 班级创建测试成功")
    else:
        print(f"\n❌ 班级创建测试失败")