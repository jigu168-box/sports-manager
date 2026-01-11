#!/usr/bin/env python3
"""
测试新的V1班级名称格式
"""

import sys
import os

# 确保使用最新的代码
if 'import_service' in sys.modules:
    del sys.modules['import_service']

# 添加backend路径
sys.path.insert(0, 'backend')

def test_v1_class_name_format():
    """测试V1班级名称格式"""
    print("=" * 60)
    print("测试V1班级名称格式（新版本）")
    print("=" * 60)
    
    # 重新导入模块
    from import_service import StudentNumberParser
    
    parser = StudentNumberParser()
    
    # 测试用例
    test_cases = [
        {
            "segment": 1,
            "grade_level": 1,
            "campus_name": "主校区",
            "class_number": 1,
            "expected": "主校区1班"  # 新格式：不包含年级信息
        },
        {
            "segment": 1,
            "grade_level": 1,
            "campus_name": "主校区",
            "class_number": 2,
            "expected": "主校区2班"
        },
        {
            "segment": 2,
            "grade_level": 2,
            "campus_name": "主校区",
            "class_number": 1,
            "expected": "主校区1班"
        },
        {
            "segment": 3,
            "grade_level": 1,
            "campus_name": "分校区",
            "class_number": 1,
            "expected": "分校区1班"
        }
    ]
    
    print("测试V1班级名称生成:")
    print("-" * 40)
    
    all_passed = True
    
    for i, case in enumerate(test_cases, 1):
        result = parser.generate_v1_class_name(
            case["segment"],
            case["grade_level"],
            case["campus_name"],
            case["class_number"]
        )
        
        print(f"测试 {i}:")
        print(f"  参数: segment={case['segment']}, grade_level={case['grade_level']}, campus='{case['campus_name']}', class={case['class_number']}")
        print(f"  结果: '{result}'")
        print(f"  期望: '{case['expected']}'")
        
        if result == case["expected"]:
            print(f"  ✅ 通过")
        else:
            print(f"  ❌ 失败")
            all_passed = False
        
        print()
    
    # 测试完整的V1编码解析流程
    print("测试完整V1编码解析流程:")
    print("-" * 40)
    
    student_numbers = ["11011", "11012", "22011"]
    
    for student_no in student_numbers:
        print(f"\n学籍号: {student_no}")
        
        # 解析学籍号
        result = parser.parse_student_number(student_no)
        
        if result.is_valid:
            # 生成班级名称
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level,
                result.campus_name,
                result.class_number
            )
            
            # 获取年级名称
            segment_info = parser.SEGMENT_MAP[result.segment]
            grade_name = segment_info["grades"][result.grade_level]
            
            print(f"  年级编号: {result.grade_code}")
            print(f"  年级名称: {grade_name}")
            print(f"  班级编号: {student_no}")
            print(f"  班级名称: {class_name}")
            print(f"  ✅ 解析成功")
        else:
            print(f"  ❌ 解析失败: {result.error_message}")
    
    return all_passed

if __name__ == "__main__":
    success = test_v1_class_name_format()
    if success:
        print(f"\n🎉 V1班级名称格式测试全部通过")
        print("✅ 班级名称格式正确：只显示校区和班级，年级信息单独显示")
    else:
        print(f"\n❌ V1班级名称格式测试失败")
    
    sys.exit(0 if success else 1)