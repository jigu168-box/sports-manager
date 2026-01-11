#!/usr/bin/env python3
"""
测试V1班级名称生成修复
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

# 强制重新加载模块
if 'import_service' in sys.modules:
    del sys.modules['import_service']

from import_service import StudentNumberParser

def test_v1_class_name_generation():
    """测试V1班级名称生成"""
    print("=" * 60)
    print("V1班级名称生成测试")
    print("=" * 60)
    
    parser = StudentNumberParser()
    
    # 测试用例
    test_cases = [
        {
            "student_no": "11011",
            "expected": "一年级主校区1班",
            "segment": 1,
            "grade_level": 1,
            "campus_name": "主校区",
            "class_number": 1
        },
        {
            "student_no": "11012", 
            "expected": "一年级主校区2班",
            "segment": 1,
            "grade_level": 1,
            "campus_name": "主校区",
            "class_number": 2
        },
        {
            "student_no": "22011",
            "expected": "八年级主校区1班",
            "segment": 2,
            "grade_level": 2,
            "campus_name": "主校区",
            "class_number": 1
        }
    ]
    
    for case in test_cases:
        print(f"\n🔍 测试学籍号: {case['student_no']}")
        
        # 1. 测试解析
        result = parser.parse_student_number(case['student_no'])
        print(f"  解析结果:")
        print(f"    - 是否有效: {result.is_valid}")
        print(f"    - 学段: {result.segment}")
        print(f"    - 年级: {result.grade_level}")
        print(f"    - 校区名称: {result.campus_name}")
        print(f"    - 班级序号: {result.class_number}")
        
        # 2. 测试班级名称生成
        if result.is_valid:
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level,
                result.campus_name,
                result.class_number
            )
            print(f"  生成的班级名称: {class_name}")
            print(f"  期望的班级名称: {case['expected']}")
            
            if class_name == case['expected']:
                print(f"  ✅ 班级名称生成正确")
            else:
                print(f"  ❌ 班级名称生成错误")
        else:
            print(f"  ❌ 解析失败: {result.error_message}")
    
    # 3. 直接测试generate_v1_class_name函数
    print(f"\n" + "=" * 40)
    print("直接测试generate_v1_class_name函数")
    print("=" * 40)
    
    direct_tests = [
        (1, 1, "主校区", 1, "一年级主校区1班"),
        (1, 2, "主校区", 1, "二年级主校区1班"),
        (2, 2, "主校区", 1, "八年级主校区1班"),
        (3, 1, "主校区", 1, "高一主校区1班")
    ]
    
    for segment, grade_level, campus_name, class_number, expected in direct_tests:
        result = parser.generate_v1_class_name(segment, grade_level, campus_name, class_number)
        print(f"generate_v1_class_name({segment}, {grade_level}, '{campus_name}', {class_number}) = '{result}'")
        print(f"期望: '{expected}'")
        if result == expected:
            print("✅ 正确")
        else:
            print("❌ 错误")
        print()

if __name__ == "__main__":
    test_v1_class_name_generation()