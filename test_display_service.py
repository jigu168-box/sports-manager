#!/usr/bin/env python3
# 显示服务测试

import sys
import os
sys.path.append('backend')

# 直接执行文件来导入类
exec(open('backend/display_service.py', encoding='utf-8').read())

def test_student_class_association_query():
    """测试学生班级关联查询"""
    print("测试学生班级关联查询...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 查询所有学生及其班级信息
    result = display_service.query_students_with_class_info()
    
    print(f"查询结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  已分配学生: {result.assigned_students}")
    print(f"  未分配学生: {result.unassigned_students}")
    print(f"  总班级数: {result.total_classes}")
    print(f"  查询成功: {result.success}")
    
    # 验证结果
    assert result.success, "查询应该成功"
    assert result.total_students > 0, "应该有学生数据"
    assert result.assigned_students + result.unassigned_students == result.total_students, "分配统计应该正确"
    
    # 检查学生显示信息
    print(f"\n学生显示信息:")
    for student in result.students:
        print(f"  {student.name} ({student.student_number}) -> {student.formatted_class_info}")
        
        # 验证显示信息格式
        assert student.student_id > 0, "学生ID应该有效"
        assert len(student.student_number) > 0, "学籍号不应为空"
        assert len(student.name) > 0, "姓名不应为空"
        assert len(student.formatted_class_info) > 0, "格式化班级信息不应为空"
        
        if student.display_status == DisplayStatus.ASSIGNED:
            # 对于从学籍号推断的学生，class_id可能为None，但应该有其他班级信息
            if student.class_id is not None:
                assert student.class_name is not None, "已分配学生应该有班级名称"
                assert student.grade_name is not None, "已分配学生应该有年级名称"
            else:
                # 从学籍号推断的情况
                assert student.grade_name is not None, "推断的学生应该有年级名称"
                assert "从学籍号推断" in (student.error_message or ""), "应该标明是推断的班级信息"
        elif student.display_status == DisplayStatus.UNASSIGNED:
            assert student.formatted_class_info == "未分配", "未分配学生应该显示'未分配'"
    
    # 检查班级显示信息
    print(f"\n班级显示信息:")
    for class_info in result.classes:
        print(f"  {class_info.formatted_display}")
        
        # 验证班级信息格式
        assert class_info.class_id > 0, "班级ID应该有效"
        assert len(class_info.class_name) > 0, "班级名称不应为空"
        assert len(class_info.grade_name) > 0, "年级名称不应为空"
        assert class_info.student_count >= 0, "学生数量应该非负"
    
    print("✅ 学生班级关联查询测试通过")
    return True

def test_unassigned_students_query():
    """测试未分配学生查询"""
    print("\n测试未分配学生查询...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 获取未分配学生
    unassigned_students = display_service.get_unassigned_students()
    
    print(f"未分配学生数量: {len(unassigned_students)}")
    
    for student in unassigned_students:
        print(f"  {student.name} ({student.student_number}) - {student.formatted_class_info}")
        
        # 验证未分配学生的状态
        assert student.display_status == DisplayStatus.UNASSIGNED, "应该是未分配状态"
        assert student.formatted_class_info == "未分配", "应该显示'未分配'"
        assert student.error_message is not None, "应该有错误信息说明"
    
    print("✅ 未分配学生查询测试通过")
    return True

def test_class_student_list():
    """测试班级学生列表查询"""
    print("\n测试班级学生列表查询...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 查询班级1的学生
    class_1_students = display_service.get_class_student_list(1)
    
    print(f"班级1学生数量: {len(class_1_students)}")
    
    for student in class_1_students:
        print(f"  {student.name} ({student.student_number})")
        
        # 验证班级学生
        assert student.class_id == 1, "应该属于班级1"
        assert student.display_status == DisplayStatus.ASSIGNED, "应该是已分配状态"
    
    print("✅ 班级学生列表查询测试通过")
    return True

def test_grade_statistics():
    """测试年级统计信息"""
    print("\n测试年级统计信息...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 获取年级统计
    stats = display_service.get_grade_statistics()
    
    print(f"年级统计信息:")
    print(f"  总年级数: {stats['total_grades']}")
    print(f"  总体已分配: {stats['overall_assigned']}")
    print(f"  总体未分配: {stats['overall_unassigned']}")
    print(f"  总体总数: {stats['overall_total']}")
    
    for grade_stat in stats['grade_statistics']:
        print(f"  {grade_stat['grade_name']}: {grade_stat['assigned_students']}/{grade_stat['total_students']} 学生, {grade_stat['class_count']} 个班级")
        
        # 验证统计数据
        assert grade_stat['total_students'] >= grade_stat['assigned_students'], "总数应该大于等于已分配数"
        assert grade_stat['class_count'] >= 0, "班级数应该非负"
    
    # 验证总体统计
    assert stats['overall_assigned'] + stats['overall_unassigned'] == stats['overall_total'], "总体统计应该一致"
    
    print("✅ 年级统计信息测试通过")
    return True

def test_class_info_formatting():
    """测试班级信息格式化"""
    print("\n测试班级信息格式化...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 测试不同的格式化情况
    test_cases = [
        ("11011", "一年级主校区1班"),
        ("22015", "八年级主校区5班"),
        ("33012", "高三主校区2班"),
        ("12999", "二年级班级999"),  # 无效班级编码
    ]
    
    for class_code, expected in test_cases:
        result = display_service.format_class_info_display(class_code)
        print(f"  {class_code} -> {result}")
        
        # 验证格式化结果
        assert isinstance(result, str), "结果应该是字符串"
        assert len(result) > 0, "结果不应为空"
        assert "班" in result, "应该包含'班'字"
    
    # 测试兼容性方法
    legacy_cases = [
        ("11", 1, "一年级", "一年级1班"),
        ("22", 5, "八年级", "八年级5班"),
        ("33", 10, None, "高三10班"),  # 无年级名称，自动推断
        ("99", 1, None, "年级991班"),  # 无效年级代码
    ]
    
    for grade_code, class_number, grade_name, expected in legacy_cases:
        result = display_service.format_class_info_display_legacy(grade_code, class_number, grade_name)
        print(f"  兼容格式 {grade_code}-{class_number} ({grade_name}) -> {result}")
        
        # 验证格式化结果
        assert isinstance(result, str), "结果应该是字符串"
        assert len(result) > 0, "结果不应为空"
        assert str(class_number) in result, "应该包含班级号"
        assert "班" in result, "应该包含'班'字"
        
        if grade_name:
            assert grade_name in result, "应该包含指定的年级名称"
    
    print("✅ 班级信息格式化测试通过")
    return True

def test_filtered_queries():
    """测试过滤查询"""
    print("\n测试过滤查询...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    display_service = DisplayService(db_manager)
    
    # 测试按年级过滤
    grade_11_result = display_service.query_students_with_class_info({"grade_code": "11"})
    print(f"一年级学生数量: {grade_11_result.total_students}")
    
    for student in grade_11_result.students:
        # 验证过滤结果
        assert student.student_number.startswith("11"), "应该是一年级学生"
    
    # 测试按班级过滤
    class_1_result = display_service.query_students_with_class_info({"class_id": 1})
    print(f"班级1学生数量: {class_1_result.total_students}")
    
    for student in class_1_result.students:
        if student.display_status == DisplayStatus.ASSIGNED:
            assert student.class_id == 1, "应该属于班级1"
    
    print("✅ 过滤查询测试通过")
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("显示服务测试")
    print("=" * 60)
    
    tests = [
        test_student_class_association_query,
        test_unassigned_students_query,
        test_class_student_list,
        test_grade_statistics,
        test_class_info_formatting,
        test_filtered_queries,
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
        print("🎉 所有显示服务测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)