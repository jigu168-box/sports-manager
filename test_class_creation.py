#!/usr/bin/env python3
# 测试班级自动创建功能

import sys
import os
sys.path.append('backend')

# 直接执行文件来导入类
exec(open('backend/import_service.py').read())

def test_class_auto_creation():
    """测试班级自动创建功能"""
    print("测试班级自动创建功能...")
    
    # 创建导入服务（使用模拟的数据库管理器）
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    import_service = ImportService(db_manager)
    
    # 准备测试数据
    student_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "110201", "姓名": "王五"},
        {"学籍号": "220101", "姓名": "赵六"},
        {"学籍号": "G330150", "姓名": "孙七"},
        {"学籍号": "invalid", "姓名": "无效学生"},  # 无效学籍号
    ]
    
    # 执行导入
    result = import_service.import_students_from_data(student_data)
    
    print(f"导入结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    print(f"  成功: {result.success}")
    print(f"  错误数: {len(result.errors)}")
    
    if result.errors:
        print("  错误信息:")
        for error in result.errors:
            print(f"    - {error}")
    
    # 验证解析结果
    valid_results = [r for r in result.parse_results if r.is_valid]
    print(f"\n有效学籍号解析结果:")
    for result_item in valid_results:
        print(f"  {result_item.original_number} -> {result_item.grade_code}年级{result_item.class_number}班")
    
    # 验证期望结果
    expected_students = 5  # 5个有效学籍号
    expected_classes = 4   # 应该创建4个班级: 11-01, 11-02, 22-01, 33-01
    
    success = True
    if result.imported_students != expected_students:
        print(f"❌ 导入学生数不匹配: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if result.created_classes != expected_classes:
        print(f"❌ 创建班级数不匹配: 期望{expected_classes}, 实际{result.created_classes}")
        success = False
    
    if success:
        print("✅ 班级自动创建功能测试通过")
    else:
        print("❌ 班级自动创建功能测试失败")
    
    return success

def test_class_name_generation():
    """测试班级名称生成"""
    print("\n测试班级名称生成...")
    
    parser = StudentNumberParser()
    
    test_cases = [
        ("11", 1, "一年级1班"),
        ("22", 5, "八年级5班"),
        ("33", 10, "高三10班"),
        ("99", 1, "未知年级1班"),  # 无效年级代码
    ]
    
    success = True
    for grade_code, class_number, expected in test_cases:
        class_name = parser.generate_class_name(grade_code, class_number)
        print(f"  {grade_code}-{class_number} -> {class_name}")
        
        if grade_code == "99":
            # 无效年级代码应该包含"未知年级"
            if "未知年级" not in class_name:
                print(f"    ❌ 无效年级代码处理错误")
                success = False
            else:
                print(f"    ✅ 正确处理无效年级代码")
        else:
            if expected not in class_name:
                print(f"    ❌ 班级名称不匹配，期望包含: {expected}")
                success = False
            else:
                print(f"    ✅ 班级名称正确")
    
    return success

def test_duplicate_class_handling():
    """测试重复班级处理"""
    print("\n测试重复班级处理...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    import_service = ImportService(db_manager)
    
    # 准备包含重复班级的测试数据
    student_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "110103", "姓名": "王五"},  # 同一个班级的多个学生
        {"学籍号": "220101", "姓名": "赵六"},
        {"学籍号": "220102", "姓名": "孙七"},  # 同一个班级的多个学生
    ]
    
    result = import_service.import_students_from_data(student_data)
    
    print(f"重复班级测试结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    
    # 应该只创建2个班级，即使有5个学生
    expected_classes = 2  # 11-01 和 22-01
    expected_students = 5
    
    success = True
    if result.created_classes != expected_classes:
        print(f"❌ 重复班级处理错误: 期望{expected_classes}个班级, 实际{result.created_classes}个")
        success = False
    
    if result.imported_students != expected_students:
        print(f"❌ 学生导入数错误: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if success:
        print("✅ 重复班级处理正确")
    else:
        print("❌ 重复班级处理错误")
    
    return success

def main():
    """主测试函数"""
    print("=" * 60)
    print("班级自动创建功能测试")
    print("=" * 60)
    
    tests = [
        test_class_auto_creation,
        test_class_name_generation,
        test_duplicate_class_handling,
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
        print("-" * 40)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有班级自动创建功能测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)