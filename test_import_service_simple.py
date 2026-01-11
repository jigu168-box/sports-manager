#!/usr/bin/env python3
# 简单的导入服务测试

import sys
import os
sys.path.append('backend')

# 直接执行文件来导入类
exec(open('backend/import_service.py').read())

def test_basic_parsing():
    """测试基本的学籍号解析功能"""
    parser = StudentNumberParser()
    
    # 测试有效的学籍号
    test_cases = [
        ("110101", True, "11", 1, 1),  # 一年级1班1号
        ("220215", True, "22", 2, 15), # 二年级2班15号
        ("G330350", True, "33", 3, 50), # G前缀高三3班50号
        ("invalid", False, "", 0, 0),   # 无效格式
        ("", False, "", 0, 0),          # 空字符串
    ]
    
    print("测试学籍号解析...")
    for student_number, expected_valid, expected_grade, expected_class, expected_seq in test_cases:
        result = parser.parse_student_number(student_number)
        
        print(f"学籍号: {student_number}")
        print(f"  有效: {result.is_valid} (期望: {expected_valid})")
        print(f"  年级: {result.grade_code} (期望: {expected_grade})")
        print(f"  班级: {result.class_number} (期望: {expected_class})")
        print(f"  序号: {result.student_sequence} (期望: {expected_seq})")
        
        if result.is_valid != expected_valid:
            print(f"  ❌ 有效性不匹配")
            return False
        
        if result.is_valid:
            if (result.grade_code != expected_grade or 
                result.class_number != expected_class or 
                result.student_sequence != expected_seq):
                print(f"  ❌ 解析结果不匹配")
                return False
            print(f"  ✅ 解析正确")
        else:
            print(f"  ✅ 正确识别为无效: {result.error_message}")
        print()
    
    return True

def test_grade_info():
    """测试年级信息获取"""
    parser = StudentNumberParser()
    
    print("测试年级信息...")
    test_grades = ["11", "22", "33", "99"]
    
    for grade_code in test_grades:
        info = parser.get_grade_info(grade_code)
        print(f"年级代码: {grade_code}")
        if info:
            print(f"  年级: {info['grade']}")
            print(f"  学段: {info['level']}")
            print(f"  数字: {info['numeric']}")
            print(f"  ✅ 有效年级")
        else:
            print(f"  ❌ 无效年级")
        print()
    
    return True

def test_class_name_generation():
    """测试班级名称生成"""
    parser = StudentNumberParser()
    
    print("测试班级名称生成...")
    test_cases = [
        ("11", 1, "一年级1班"),
        ("22", 5, "八年级5班"),
        ("33", 10, "高三10班"),
    ]
    
    for grade_code, class_number, expected_pattern in test_cases:
        class_name = parser.generate_class_name(grade_code, class_number)
        print(f"年级代码: {grade_code}, 班级号: {class_number}")
        print(f"  生成名称: {class_name}")
        print(f"  期望包含: {expected_pattern}")
        
        if expected_pattern in class_name:
            print(f"  ✅ 名称正确")
        else:
            print(f"  ❌ 名称不匹配")
            return False
        print()
    
    return True

def test_batch_parsing():
    """测试批量解析"""
    parser = StudentNumberParser()
    
    print("测试批量解析...")
    student_numbers = ["110101", "220215", "G330350", "invalid", ""]
    
    results = parser.batch_parse(student_numbers)
    stats = parser.get_parse_statistics(results)
    
    print(f"总数: {stats['total']}")
    print(f"有效: {stats['valid']}")
    print(f"无效: {stats['invalid']}")
    print(f"成功率: {stats['success_rate']:.2%}")
    print(f"格式分布: {stats['format_distribution']}")
    print(f"年级分布: {stats['grade_distribution']}")
    
    if stats['total'] == len(student_numbers):
        print("✅ 批量解析统计正确")
        return True
    else:
        print("❌ 批量解析统计错误")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("导入服务 - 学籍号解析器测试")
    print("=" * 50)
    
    tests = [
        test_basic_parsing,
        test_grade_info,
        test_class_name_generation,
        test_batch_parsing,
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_func.__name__} 通过")
            else:
                print(f"❌ {test_func.__name__} 失败")
        except Exception as e:
            print(f"❌ {test_func.__name__} 异常: {e}")
        print("-" * 30)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！学籍号解析器实现正确。")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)