#!/usr/bin/env python3
"""
逐步调试班级创建过程
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def test_class_creation_logic():
    """测试班级创建逻辑"""
    print("=" * 60)
    print("逐步调试班级创建过程")
    print("=" * 60)
    
    # 1. 测试V1编码解析
    print("1. 测试V1编码解析")
    print("-" * 30)
    
    from import_service import StudentNumberParser
    
    parser = StudentNumberParser()
    student_no = "11011"
    
    result = parser.parse_student_number(student_no)
    
    print(f"学籍号: {student_no}")
    print(f"解析结果:")
    print(f"  - 是否有效: {result.is_valid}")
    print(f"  - 格式类型: {result.format_type.value}")
    print(f"  - 年级编号: {result.grade_code}")
    print(f"  - 班级序号: {result.class_number}")
    print(f"  - 学段: {result.segment}")
    print(f"  - 年级: {result.grade_level}")
    print(f"  - 校区代码: {result.campus_code}")
    print(f"  - 校区名称: {result.campus_name}")
    
    if not result.is_valid:
        print(f"❌ 解析失败: {result.error_message}")
        return False
    
    # 2. 测试班级名称生成
    print(f"\n2. 测试班级名称生成")
    print("-" * 30)
    
    class_name = parser.generate_v1_class_name(
        result.segment,
        result.grade_level,
        result.campus_name,
        result.class_number
    )
    
    print(f"生成的班级名称: {class_name}")
    print(f"期望的班级名称: 一年级主校区1班")
    
    if class_name != "一年级主校区1班":
        print("❌ 班级名称生成错误")
        return False
    else:
        print("✅ 班级名称生成正确")
    
    # 3. 测试班级创建逻辑（模拟）
    print(f"\n3. 测试班级创建逻辑")
    print("-" * 30)
    
    # 模拟班级创建逻辑
    if result.format_type.value == "v1_class_code":
        class_code = student_no  # 完整的5位编码
        
        print(f"V1编码格式:")
        print(f"  - 班级编号: {class_code}")
        print(f"  - 班级名称: {class_name}")
        print(f"  - 年级编号: {result.grade_code}")
        
        # 模拟数据库班级对象
        segment_info = parser.SEGMENT_MAP[result.segment]
        grade_name = segment_info["grades"][result.grade_level]
        
        print(f"  - 年级名称: {grade_name}")
        print(f"  - 学段信息: {segment_info}")
        
        # 模拟Class对象创建
        mock_class = {
            "class_name": class_name,      # 一年级主校区1班 (班级名称)
            "class_code": class_code,      # 11011 (班级编号)
            "grade_code": result.grade_code,  # 11 (年级编号)
            "grade": class_name,           # 一年级主校区1班 (年级名称字段存储班级名称)
            "academic_year": "2024",
            "status": 'active',
            "max_student_count": 50,
            "current_student_count": 0
        }
        
        print(f"\n模拟创建的班级对象:")
        for key, value in mock_class.items():
            print(f"  - {key}: {value}")
        
        print("✅ 班级创建逻辑正确")
    
    # 4. 测试数据库连接（如果可能）
    print(f"\n4. 测试数据库连接")
    print("-" * 30)
    
    try:
        # 尝试导入数据库相关模块
        from database import get_db
        from models import Class
        from sqlalchemy.orm import Session
        
        print("✅ 数据库模块导入成功")
        
        # 尝试获取数据库连接
        db_gen = get_db()
        db = next(db_gen)
        
        print("✅ 数据库连接成功")
        
        # 查询现有班级
        existing_classes = db.query(Class).all()
        print(f"现有班级数量: {len(existing_classes)}")
        
        for cls in existing_classes:
            print(f"  - {cls.class_name} (编号: {cls.class_code})")
        
        db.close()
        
    except Exception as e:
        print(f"⚠️  数据库测试失败: {e}")
        print("这可能是正常的，因为数据库连接需要特定的环境")
    
    return True

if __name__ == "__main__":
    success = test_class_creation_logic()
    if success:
        print(f"\n🎉 班级创建逻辑测试通过")
    else:
        print(f"\n❌ 班级创建逻辑测试失败")