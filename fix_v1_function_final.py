#!/usr/bin/env python3
"""
最终修复V1班级名称生成函数
"""

import re

def fix_v1_function():
    """修复V1函数"""
    
    # 读取文件
    with open('backend/import_service.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并替换generate_v1_class_name函数
    pattern = r'(def generate_v1_class_name\(self, segment: int, grade_level: int, campus_name: str, class_number: int\) -> str:.*?""".*?""")(.*?)(def \w+|$)'
    
    def replacement(match):
        function_header = match.group(1)
        next_function = match.group(3) if match.group(3) else ''
        
        new_body = '''
        # Generate class name: campus + class_number + 班
        # Grade info is displayed separately in grade_code and grade fields
        return f"{campus_name}{class_number}班"
    
    '''
        
        return function_header + new_body + next_function
    
    # 执行替换
    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # 如果没有匹配到，尝试手动查找和替换
    if new_content == content:
        print("正则表达式替换失败，尝试手动替换...")
        
        # 查找函数开始位置
        start_marker = 'def generate_v1_class_name(self, segment: int, grade_level: int, campus_name: str, class_number: int) -> str:'
        start_pos = content.find(start_marker)
        
        if start_pos != -1:
            # 查找函数结束位置（下一个def或文件结束）
            search_start = start_pos + len(start_marker)
            next_def_pos = content.find('\n    def ', search_start)
            
            if next_def_pos == -1:
                # 如果没有下一个函数，查找类结束或文件结束
                next_def_pos = len(content)
            
            # 提取函数头部（到docstring结束）
            docstring_end = content.find('"""', content.find('"""', start_pos) + 3) + 3
            
            if docstring_end > start_pos:
                function_header = content[start_pos:docstring_end]
                
                new_function = function_header + '''
        # Generate class name: campus + class_number + 班
        # Grade info is displayed separately in grade_code and grade fields
        return f"{campus_name}{class_number}班"
    
    '''
                
                # 替换函数
                new_content = content[:start_pos] + new_function + content[next_def_pos:]
                print("✅ 手动替换成功")
            else:
                print("❌ 无法找到docstring结束位置")
                return False
        else:
            print("❌ 无法找到函数定义")
            return False
    else:
        print("✅ 正则表达式替换成功")
    
    # 写回文件
    with open('backend/import_service.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 文件已更新")
    return True

if __name__ == "__main__":
    success = fix_v1_function()
    if success:
        print("🎉 V1函数修复完成")
    else:
        print("❌ V1函数修复失败")