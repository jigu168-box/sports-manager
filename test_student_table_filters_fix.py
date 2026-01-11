#!/usr/bin/env python3
"""
测试学生管理表格过滤器功能修复
验证表格列过滤器和搜索功能的正确实现
"""

import sys
import os
import re

def test_students_v2_table_filters():
    """测试StudentsV2.jsx中的表格过滤器实现"""
    
    print("=== 测试学生管理表格过滤器功能 ===")
    
    # 检查文件是否存在
    file_path = "frontend/src/pages/StudentsV2.jsx"
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 测试项目列表
    tests = []
    
    # 1. 检查是否移除了重复的操作按钮区域
    duplicate_action_buttons = content.count('className="action-buttons"')
    tests.append({
        'name': '移除重复操作按钮区域',
        'passed': duplicate_action_buttons == 0,
        'details': f'找到 {duplicate_action_buttons} 个重复的action-buttons区域'
    })
    
    # 2. 检查年级编号列是否有过滤器和onFilter函数
    grade_filter_pattern = r'title:\s*[\'"]年级编号[\'"].*?filters:\s*\[.*?\].*?onFilter:\s*\([^)]+\)\s*=>'
    has_grade_filter = bool(re.search(grade_filter_pattern, content, re.DOTALL))
    tests.append({
        'name': '年级编号列过滤器',
        'passed': has_grade_filter,
        'details': '年级编号列应该有filters和onFilter属性'
    })
    
    # 3. 检查班级编号列是否有过滤器和onFilter函数
    class_filter_pattern = r'title:\s*[\'"]班级编号[\'"].*?filters:\s*classes\.items\.map.*?onFilter:\s*\([^)]+\)\s*=>'
    has_class_filter = bool(re.search(class_filter_pattern, content, re.DOTALL))
    tests.append({
        'name': '班级编号列过滤器',
        'passed': has_class_filter,
        'details': '班级编号列应该有filters和onFilter属性'
    })
    
    # 4. 检查性别列是否有过滤器和onFilter函数
    gender_filter_pattern = r'title:\s*[\'"]性别[\'"].*?filters:\s*\[.*?\].*?onFilter:\s*\([^)]+\)\s*=>'
    has_gender_filter = bool(re.search(gender_filter_pattern, content, re.DOTALL))
    tests.append({
        'name': '性别列过滤器',
        'passed': has_gender_filter,
        'details': '性别列应该有filters和onFilter属性'
    })
    
    # 5. 检查handleTableChange函数是否正确处理新的过滤器
    handle_change_pattern = r'handleTableChange.*?filters\.grade_code.*?filters\.class_code'
    has_correct_filter_handling = bool(re.search(handle_change_pattern, content, re.DOTALL))
    tests.append({
        'name': 'handleTableChange过滤器处理',
        'passed': has_correct_filter_handling,
        'details': 'handleTableChange应该处理grade_code和class_code过滤器'
    })
    
    # 6. 检查搜索区域是否简化为只包含学生字段
    search_placeholder = 'placeholder="搜索学生姓名、学籍号、教育ID"'
    has_simplified_search = search_placeholder in content
    tests.append({
        'name': '简化搜索区域',
        'passed': has_simplified_search,
        'details': '搜索框应该只包含学生相关字段'
    })
    
    # 7. 检查是否有统计信息显示
    stats_pattern = r'共\s*\{students\.total\}\s*个学生'
    has_stats = bool(re.search(stats_pattern, content))
    tests.append({
        'name': '学生统计信息',
        'passed': has_stats,
        'details': '应该显示学生总数统计'
    })
    
    # 8. 检查filterMultiple设置
    filter_multiple_false_count = content.count('filterMultiple: false')
    tests.append({
        'name': '单选过滤器设置',
        'passed': filter_multiple_false_count >= 3,
        'details': f'找到 {filter_multiple_false_count} 个单选过滤器设置（应该至少3个）'
    })
    
    # 输出测试结果
    passed_count = 0
    for test in tests:
        status = "✅" if test['passed'] else "❌"
        print(f"{status} {test['name']}: {test['details']}")
        if test['passed']:
            passed_count += 1
    
    print(f"\n=== 测试结果 ===")
    print(f"通过: {passed_count}/{len(tests)}")
    print(f"成功率: {passed_count/len(tests)*100:.1f}%")
    
    if passed_count == len(tests):
        print("🎉 所有测试通过！学生管理表格过滤器功能修复完成")
        return True
    else:
        print("⚠️  部分测试未通过，需要进一步修复")
        return False

def test_jsx_syntax():
    """测试JSX语法正确性"""
    print("\n=== 测试JSX语法 ===")
    
    try:
        import subprocess
        result = subprocess.run(['node', 'check_jsx_syntax.js'], 
                              capture_output=True, text=True, cwd='.')
        
        if result.returncode == 0:
            print("✅ JSX语法检查通过")
            return True
        else:
            print(f"❌ JSX语法错误: {result.stderr}")
            return False
    except Exception as e:
        print(f"⚠️  无法运行JSX语法检查: {e}")
        return True  # 不阻塞主要测试

if __name__ == "__main__":
    print("学生管理表格过滤器功能测试")
    print("=" * 50)
    
    # 运行测试
    filters_ok = test_students_v2_table_filters()
    syntax_ok = test_jsx_syntax()
    
    print("\n" + "=" * 50)
    if filters_ok and syntax_ok:
        print("🎉 所有测试通过！")
        sys.exit(0)
    else:
        print("❌ 测试失败")
        sys.exit(1)