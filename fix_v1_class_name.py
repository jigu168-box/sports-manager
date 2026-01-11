#!/usr/bin/env python3
"""
修复V1班级名称生成问题
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, 'backend')

def fix_and_test():
    """修复并测试V1班级名称生成"""
    
    # 读取当前文件内容
    file_path = 'backend/import_service.py'
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并替换generate_v1_class_name函数
    old_function = '''    def generate_v1_class_name(self, segment: int, grade_level: int, campus_name: str, class_number: int) -> str:
        """生成V1编码的班级名称
        
        Args:
            segment: 学段 (1=小学, 2=初中, 3=高中)
            grade_level: 年级 (1-6)
            campus_name: 校区名称
            class_number: 班级序号
            
        Returns:
            str: V1格式的班级名称 (如: 主校区1班)
        """
        return f"{campus_name}{class_number}班"'''
    
    new_function = '''    def generate_v1_class_name(self, segment: int, grade_level: int, campus_name: str, class_number: int) -> str:
        """Generate V1 class name
        
        Args:
            segment: School segment (1=primary, 2=middle, 3=high)
            grade_level: Grade level (1-6)
            campus_name: Campus name
            class_number: Class number
            
        Returns:
            str: V1 format class name (e.g. 一年级主校区1班)
        """
        # Get grade name
        segment_info = self.SEGMENT_MAP[segment]
        grade_name = segment_info["grades"][grade_level]
        
        # Generate complete class name: grade + campus + class_number + 班
        return f"{grade_name}{campus_name}{class_number}班"'''
    
    if old_function in content:
        print("✅ 找到旧函数，正在替换...")
        content = content.replace(old_function, new_function)
        
        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ 函数已替换")
    else:
        print("⚠️  未找到完全匹配的旧函数")
        
        # 查找函数位置
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'def generate_v1_class_name' in line:
                print(f"找到函数定义在第 {i+1} 行: {line.strip()}")
                
                # 显示函数内容
                j = i + 1
                while j < len(lines) and (lines[j].startswith('        ') or lines[j].strip() == '' or lines[j].strip().startswith('"""') or lines[j].strip().startswith('"')):
                    print(f"第 {j+1} 行: {lines[j]}")
                    j += 1
                break
    
    # 测试修复后的函数
    print("\n测试修复后的函数:")
    
    # 重新导入模块
    if 'import_service' in sys.modules:
        del sys.modules['import_service']
    
    from import_service import StudentNumberParser
    
    parser = StudentNumberParser()
    
    test_cases = [
        (1, 1, "主校区", 1, "一年级主校区1班"),
        (1, 2, "主校区", 1, "二年级主校区1班"),
        (2, 2, "主校区", 1, "八年级主校区1班"),
        (3, 1, "主校区", 1, "高一主校区1班")
    ]
    
    for segment, grade_level, campus_name, class_number, expected in test_cases:
        result = parser.generate_v1_class_name(segment, grade_level, campus_name, class_number)
        print(f"generate_v1_class_name({segment}, {grade_level}, '{campus_name}', {class_number}) = '{result}'")
        print(f"期望: '{expected}'")
        if result == expected:
            print("✅ 正确")
        else:
            print("❌ 错误")
        print()

if __name__ == "__main__":
    fix_and_test()