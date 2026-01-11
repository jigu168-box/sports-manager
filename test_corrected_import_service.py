#!/usr/bin/env python3
# 测试修正后的导入服务 - 支持V1编码规则

import sys
sys.path.append('backend')

# 导入修正后的导入服务
exec(open('backend/import_service_corrected.py', encoding='utf-8').read())

def test_v1_class_code_parsing():
    """测试V1班级编码解析"""
    print("测试V1班级编码解析...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # V1格式测试数据
    v1_data = [
        {"学籍号": "11011", "姓名": "张三"},  # 一年级主校区1班
        {"学籍号": "11012", "姓名": "李四"},  # 一年级主校区2班
        {"学籍号": "12021", "姓名": "王五"},  # 二年级分校区1班
        {"学籍号": "21031", "姓名": "赵六"},  # 七年级新校区1班
    ]
    
    result = service.import_students_from_data(v1_data)
    
    print(f"V1格式导入结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    print(f"  成功: {result.success}")
    
    if result.errors:
        print("  错误:")
        for error in result.errors:
            print(f"    - {error}")
    
    print("\n解析结果详情:")
    for i, parse_result in enumerate(result.parse_results):
        if parse_result.is_valid:
            print(f"  {parse_result.original_number} -> {parse_result.grade_code}年级 {parse_result.campus_name}{parse_result.class_number}班")
        else:
            print(f"  {parse_result.original_number} -> 解析失败: {parse_result.error_message}")
    
    # 验证期望结果
    expected_students = 4
    expected_classes = 4  # 4个不同的班级
    
    success = True
    if result.imported_students != expected_students:
        print(f"❌ 导入学生数不匹配: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if result.created_classes != expected_classes:
        print(f"❌ 创建班级数不匹配: 期望{expected_classes}, 实际{result.created_classes}")
        success = False
    
    if success:
        print("✅ V1班级编码解析测试通过")
    else:
        print("❌ V1班级编码解析测试失败")
    
    return success

def test_mixed_format_parsing():
    """测试混合格式解析"""
    print("\n测试混合格式解析...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 混合格式测试数据
    mixed_data = [
        {"学籍号": "11011", "姓名": "张三"},    # V1格式: 一年级主校区1班
        {"学籍号": "110101", "姓名": "李四"},   # 标准格式: 一年级1班1号
        {"学籍号": "G220215", "姓名": "王五"},  # G前缀格式: 八年级2班15号
        {"学籍号": "12021", "姓名": "赵六"},    # V1格式: 二年级分校区1班
        {"学籍号": "invalid", "姓名": "孙七"},  # 无效格式
    ]
    
    result = service.import_students_from_data(mixed_data)
    
    print(f"混合格式导入结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    print(f"  成功: {result.success}")
    
    if result.errors:
        print("  错误:")
        for error in result.errors:
            print(f"    - {error}")
    
    print("\n解析结果详情:")
    for parse_result in result.parse_results:
        if parse_result.is_valid:
            if parse_result.campus_code:
                # V1格式
                class_name = f"{parse_result.grade_code}年级{parse_result.campus_name}{parse_result.class_number}班"
            else:
                # 标准格式
                grade_info = service.parser.get_grade_info(parse_result.grade_code)
                class_name = f"{grade_info['grade']}{parse_result.class_number}班"
            print(f"  {parse_result.original_number} ({parse_result.format_type.value}) -> {class_name}")
        else:
            print(f"  {parse_result.original_number} -> 解析失败: {parse_result.error_message}")
    
    # 验证期望结果
    expected_students = 4  # 4个有效学籍号
    expected_classes = 4   # 4个不同的班级
    
    success = True
    if result.imported_students != expected_students:
        print(f"❌ 导入学生数不匹配: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if result.created_classes != expected_classes:
        print(f"❌ 创建班级数不匹配: 期望{expected_classes}, 实际{result.created_classes}")
        success = False
    
    if success:
        print("✅ 混合格式解析测试通过")
    else:
        print("❌ 混合格式解析测试失败")
    
    return success

def test_class_name_generation():
    """测试班级名称生成"""
    print("\n测试班级名称生成...")
    
    parser = StudentNumberParser()
    
    test_cases = [
        # V1格式班级名称
        ("11", 1, "01", "一年级主校区1班", "主校区1班"),
        ("12", 2, "02", "二年级分校区2班", "分校区2班"),
        ("21", 3, "03", "七年级新校区3班", "新校区3班"),
        
        # 标准格式班级名称
        ("11", 5, None, "一年级5班", None),
        ("22", 10, None, "八年级10班", None),
    ]
    
    success = True
    for grade_code, class_number, campus_code, expected_full, expected_short in test_cases:
        full_name = parser.generate_class_name(grade_code, class_number, campus_code)
        
        print(f"  {grade_code}-{class_number}-{campus_code or 'None'} -> {full_name}")
        
        if expected_full not in full_name:
            print(f"    ❌ 完整名称不匹配，期望包含: {expected_full}")
            success = False
        else:
            print(f"    ✅ 完整名称正确")
        
        if campus_code and expected_short:
            short_name = parser.generate_short_class_name(campus_code, class_number)
            print(f"    短名称: {short_name}")
            if expected_short not in short_name:
                print(f"    ❌ 短名称不匹配，期望包含: {expected_short}")
                success = False
            else:
                print(f"    ✅ 短名称正确")
    
    if success:
        print("✅ 班级名称生成测试通过")
    else:
        print("❌ 班级名称生成测试失败")
    
    return success

def test_backward_compatibility():
    """测试向后兼容性"""
    print("\n测试向后兼容性...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 原有标准格式应该仍然工作
    standard_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "220215", "姓名": "李四"},
        {"学籍号": "G330350", "姓名": "王五"},
    ]
    
    result = service.import_students_from_data(standard_data)
    
    print(f"向后兼容性测试结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    print(f"  成功: {result.success}")
    
    # 验证所有标准格式都能正确解析
    success = result.imported_students == 3 and result.created_classes == 3
    
    if success:
        print("✅ 向后兼容性测试通过")
    else:
        print("❌ 向后兼容性测试失败")
    
    return success

def main():
    """主测试函数"""
    print("=" * 70)
    print("修正后的导入服务测试 - 支持V1编码规则")
    print("=" * 70)
    
    tests = [
        test_v1_class_code_parsing,
        test_mixed_format_parsing,
        test_class_name_generation,
        test_backward_compatibility,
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
        print("-" * 50)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有修正后的导入服务测试通过！")
        print("\n✅ 现在支持的格式:")
        print("  - V1 5位格式: 11011 -> 一年级主校区1班")
        print("  - 标准6位格式: 110101 -> 一年级1班1号")
        print("  - G前缀格式: G220215 -> 八年级2班15号")
        print("  - 完全向后兼容原有逻辑")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)