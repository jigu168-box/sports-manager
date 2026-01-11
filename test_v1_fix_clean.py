#!/usr/bin/env python3
"""
测试V1编码解析器修复 - 干净版本
"""

import sys
import os
sys.path.append('backend')

from import_service_v1_fix import V1StudentNumberParser, StudentNumberFormat

def test_v1_parser():
    """测试V1编码解析器"""
    print("🧪 测试V1编码解析器")
    print("=" * 50)
    
    parser = V1StudentNumberParser()
    
    # 测试用例
    test_cases = [
        {
            "input": "11011",
            "expected": {
                "format_type": StudentNumberFormat.V1_CLASS_CODE,
                "grade_code": "11",
                "class_number": 1,
                "campus_name": "主校区",
                "segment": 1,
                "grade_level": 1,
                "is_valid": True
            },
            "description": "小学一年级主校区1班"
        },
        {
            "input": "11012",
            "expected": {
                "format_type": StudentNumberFormat.V1_CLASS_CODE,
                "grade_code": "11",
                "class_number": 2,
                "campus_name": "主校区",
                "segment": 1,
                "grade_level": 1,
                "is_valid": True
            },
            "description": "小学一年级主校区2班"
        },
        {
            "input": "22011",
            "expected": {
                "format_type": StudentNumberFormat.V1_CLASS_CODE,
                "grade_code": "22",
                "class_number": 1,
                "campus_name": "主校区",
                "segment": 2,
                "grade_level": 2,
                "is_valid": True
            },
            "description": "初中二年级(八年级)主校区1班"
        }
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        input_code = test_case["input"]
        expected = test_case["expected"]
        description = test_case["description"]
        
        print(f"\n📋 测试 {i}: {input_code} ({description})")
        
        # 解析
        result = parser.parse_student_number(input_code)
        
        # 验证结果
        success = True
        errors = []
        
        if result.format_type != expected["format_type"]:
            errors.append(f"格式类型错误: 期望 {expected['format_type']}, 实际 {result.format_type}")
            success = False
        
        if result.grade_code != expected["grade_code"]:
            errors.append(f"年级编号错误: 期望 {expected['grade_code']}, 实际 {result.grade_code}")
            success = False
        
        if result.class_number != expected["class_number"]:
            errors.append(f"班级序号错误: 期望 {expected['class_number']}, 实际 {result.class_number}")
            success = False
        
        if result.campus_name != expected["campus_name"]:
            errors.append(f"校区名称错误: 期望 {expected['campus_name']}, 实际 {result.campus_name}")
            success = False
        
        if result.segment != expected["segment"]:
            errors.append(f"学段错误: 期望 {expected['segment']}, 实际 {result.segment}")
            success = False
        
        if result.grade_level != expected["grade_level"]:
            errors.append(f"年级错误: 期望 {expected['grade_level']}, 实际 {result.grade_level}")
            success = False
        
        if result.is_valid != expected["is_valid"]:
            errors.append(f"有效性错误: 期望 {expected['is_valid']}, 实际 {result.is_valid}")
            success = False
        
        if success:
            print(f"  ✅ 解析成功")
            print(f"     年级编号: {result.grade_code}")
            print(f"     班级编号: {result.class_code_full}")
            print(f"     校区: {result.campus_name}")
            print(f"     班级序号: {result.class_number}")
            
            # 测试班级名称生成
            class_name = parser.generate_v1_class_name(
                result.segment, 
                result.grade_level, 
                result.campus_name, 
                result.class_number
            )
            print(f"     班级名称: {class_name}")
            
            success_count += 1
        else:
            print(f"  ❌ 解析失败")
            for error in errors:
                print(f"     - {error}")
            if result.error_message:
                print(f"     错误信息: {result.error_message}")
    
    # 总结
    print(f"\n" + "=" * 50)
    print(f"📊 测试结果: {success_count}/{total_count} 成功")
    success_rate = success_count / total_count * 100
    print(f"📈 成功率: {success_rate:.1f}%")
    
    if success_count == total_count:
        print("🎉 V1编码解析器测试通过！")
        return True
    else:
        print("❌ V1编码解析器测试失败")
        return False

def main():
    """主测试函数"""
    print("🔧 V1编码解析器修复测试")
    print("=" * 60)
    
    # 测试解析器
    parser_success = test_v1_parser()
    
    # 总结
    print(f"\n" + "=" * 60)
    print("🏁 测试总结:")
    print(f"  解析器测试: {'✅ 通过' if parser_success else '❌ 失败'}")
    
    print(f"\n{'🎉 V1解析器测试通过！' if parser_success else '❌ V1解析器测试失败'}")
    
    return parser_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)