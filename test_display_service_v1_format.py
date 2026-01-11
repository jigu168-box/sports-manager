#!/usr/bin/env python3
# 显示服务V1编码格式测试

import sys
import os
sys.path.append('backend')

# 直接执行文件来导入类
exec(open('backend/display_service.py', encoding='utf-8').read())

def test_v1_class_code_parsing():
    """测试V1班级编码解析"""
    print("测试V1班级编码解析...")
    
    formatter = ClassDisplayFormatter()
    
    # 测试用例: (班级编码, 期望的年级代码, 期望的班级编码, 期望的完整名称)
    test_cases = [
        ("11011", "11", "011", "一年级主校区1班"),
        ("11012", "11", "012", "一年级主校区2班"),
        ("22021", "22", "021", "八年级分校区1班"),
        ("33011", "33", "011", "高三主校区1班"),
        ("12345", "12", "345", "二年级班级345"),  # 未知班级编码
        ("999", "999", "000", "未知班级"),  # 无效长度
    ]
    
    for class_code, expected_grade, expected_class, expected_full in test_cases:
        grade_code, class_part, full_name = formatter.parse_class_code(class_code)
        print(f"  {class_code} -> 年级:{grade_code}, 班级:{class_part}, 全名:{full_name}")
        
        if len(class_code) == 5:
            assert grade_code == expected_grade, f"年级代码不匹配: {grade_code} != {expected_grade}"
            assert class_part == expected_class, f"班级编码不匹配: {class_part} != {expected_class}"
        
        assert len(full_name) > 0, "完整名称不应为空"
    
    print("✅ V1班级编码解析测试通过")
    return True

def test_student_number_class_inference():
    """测试从学籍号推断班级信息"""
    print("\n测试从学籍号推断班级信息...")
    
    formatter = ClassDisplayFormatter()
    
    # 测试用例: (学籍号, 期望状态, 期望年级名称, 期望班级名称)
    test_cases = [
        ("1101101", "assigned", "一年级", "主校区1班"),
        ("1101202", "assigned", "一年级", "主校区2班"),
        ("2202101", "assigned", "八年级", "分校区1班"),
        ("3301103", "assigned", "高三", "主校区1班"),
        ("999", "unassigned", "未分配", "未分配"),  # 无效学籍号
    ]
    
    for student_number, expected_status, expected_grade, expected_class in test_cases:
        class_info = formatter.format_student_class_info(student_number)
        print(f"  {student_number} -> {class_info['full_display']} (状态: {class_info['status']})")
        
        assert class_info['status'] == expected_status, f"状态不匹配: {class_info['status']} != {expected_status}"
        
        if expected_status == "assigned":
            assert expected_grade in class_info['grade_name'], f"年级名称不匹配: {class_info['grade_name']}"
            assert expected_class in class_info['class_name'], f"班级名称不匹配: {class_info['class_name']}"
    
    print("✅ 从学籍号推断班级信息测试通过")
    return True

def test_display_service_with_v1_format():
    """测试显示服务使用V1格式"""
    print("\n测试显示服务使用V1格式...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 查询学生信息
    result = display_service.query_students_with_class_info()
    
    print(f"查询结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  已分配学生: {result.assigned_students}")
    print(f"  未分配学生: {result.unassigned_students}")
    
    # 检查学生显示信息是否使用了V1格式
    print(f"\n学生显示信息 (V1格式):")
    for student in result.students:
        print(f"  {student.name} ({student.student_number}) -> {student.formatted_class_info}")
        
        # 验证V1格式的特征
        if student.display_status == DisplayStatus.ASSIGNED:
            # 检查是否包含"主校区"或"分校区"等V1特有的信息
            if len(student.student_number) >= 5 and student.student_number[:5] in ["11011", "22011"]:
                # 这些应该显示为主校区班级
                assert "主校区" in student.formatted_class_info or "班" in student.formatted_class_info, \
                    f"V1格式应该包含校区信息或班级信息: {student.formatted_class_info}"
    
    # 检查班级显示信息
    print(f"\n班级显示信息 (V1格式):")
    for class_info in result.classes:
        print(f"  {class_info.formatted_display}")
        
        # 验证班级显示格式
        assert "班" in class_info.formatted_display, "班级显示应该包含'班'字"
        assert "人)" in class_info.formatted_display, "班级显示应该包含学生数量"
    
    print("✅ 显示服务V1格式测试通过")
    return True

def test_class_code_validation():
    """测试班级编码验证"""
    print("\n测试班级编码验证...")
    
    formatter = ClassDisplayFormatter()
    
    # 测试用例: (班级编码, 是否有效)
    test_cases = [
        ("11011", True),   # 有效的一年级主校区1班
        ("22021", True),   # 有效的八年级分校区1班
        ("33012", True),   # 有效的高三主校区2班
        ("1101", False),   # 长度不足
        ("110111", False), # 长度过长
        ("ab011", False),  # 年级代码非数字
        ("1101a", False),  # 班级编码非数字
        ("99011", False),  # 无效年级代码
    ]
    
    for class_code, expected_valid in test_cases:
        is_valid = formatter.validate_class_code(class_code)
        print(f"  {class_code} -> {'有效' if is_valid else '无效'}")
        
        assert is_valid == expected_valid, f"验证结果不匹配: {class_code} 期望 {expected_valid}, 实际 {is_valid}"
    
    print("✅ 班级编码验证测试通过")
    return True

def test_school_level_mapping():
    """测试学段映射"""
    print("\n测试学段映射...")
    
    formatter = ClassDisplayFormatter()
    
    # 测试用例: (年级代码, 期望学段)
    test_cases = [
        ("11", "小学"),
        ("16", "小学"),
        ("21", "初中"),
        ("23", "初中"),
        ("31", "高中"),
        ("33", "高中"),
        ("99", "未知学段"),
    ]
    
    for grade_code, expected_level in test_cases:
        school_level = formatter.get_school_level(grade_code)
        print(f"  年级{grade_code} -> {school_level}")
        
        assert school_level == expected_level, f"学段映射不匹配: {grade_code} 期望 {expected_level}, 实际 {school_level}"
    
    print("✅ 学段映射测试通过")
    return True

def test_format_methods():
    """测试各种格式化方法"""
    print("\n测试各种格式化方法...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 测试新的format_class_info_display方法
    test_class_codes = ["11011", "22021", "33012"]
    
    for class_code in test_class_codes:
        formatted = display_service.format_class_info_display(class_code)
        print(f"  班级编码 {class_code} -> {formatted}")
        
        assert len(formatted) > 0, "格式化结果不应为空"
        assert "班" in formatted, "应该包含'班'字"
    
    # 测试兼容性方法
    legacy_formatted = display_service.format_class_info_display_legacy("11", 1, "一年级")
    print(f"  兼容格式: {legacy_formatted}")
    assert legacy_formatted == "一年级1班", "兼容格式应该正确"
    
    print("✅ 格式化方法测试通过")
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("显示服务V1编码格式测试")
    print("=" * 60)
    
    tests = [
        test_v1_class_code_parsing,
        test_student_number_class_inference,
        test_display_service_with_v1_format,
        test_class_code_validation,
        test_school_level_mapping,
        test_format_methods,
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
            import traceback
            traceback.print_exc()
        print("-" * 40)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有V1格式测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)