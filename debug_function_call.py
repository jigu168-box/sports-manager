#!/usr/bin/env python3
"""
调试函数调用问题
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def test_direct_import():
    """直接导入并测试"""
    print("=" * 50)
    print("直接导入测试")
    print("=" * 50)
    
    # 直接导入
    from import_service import StudentNumberParser
    
    parser = StudentNumberParser()
    
    # 检查SEGMENT_MAP
    print("SEGMENT_MAP内容:")
    for segment, info in parser.SEGMENT_MAP.items():
        print(f"  {segment}: {info}")
    
    # 测试generate_v1_class_name
    print("\n测试generate_v1_class_name:")
    
    # 测试参数
    segment = 1
    grade_level = 1
    campus_name = "主校区"
    class_number = 1
    
    print(f"参数: segment={segment}, grade_level={grade_level}, campus_name='{campus_name}', class_number={class_number}")
    
    # 手动执行函数逻辑
    print("\n手动执行函数逻辑:")
    segment_info = parser.SEGMENT_MAP[segment]
    print(f"segment_info: {segment_info}")
    
    grade_name = segment_info["grades"][grade_level]
    print(f"grade_name: '{grade_name}'")
    
    expected_result = f"{grade_name}{campus_name}{class_number}班"
    print(f"期望结果: '{expected_result}'")
    
    # 调用实际函数
    actual_result = parser.generate_v1_class_name(segment, grade_level, campus_name, class_number)
    print(f"实际结果: '{actual_result}'")
    
    # 比较
    if actual_result == expected_result:
        print("✅ 结果匹配")
    else:
        print("❌ 结果不匹配")
        
        # 调试函数内部
        print("\n调试函数内部:")
        import inspect
        source = inspect.getsource(parser.generate_v1_class_name)
        print("函数源码:")
        print(source)

if __name__ == "__main__":
    test_direct_import()