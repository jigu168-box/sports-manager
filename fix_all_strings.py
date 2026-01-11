#!/usr/bin/env python3
"""
修复所有字符串问题
"""

import re

def fix_all_strings():
    file_path = "backend/routes/v2/academic/students.py"
    
    # 读取文件
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # 修复所有不完整的字符串
    # 使用正则表达式找到所有不完整的字符串并修复
    
    # 修复年级相关的字符串
    content = re.sub(r"'(\d+)': '([^']*)\?,", r"'\1': '\2级',", content)
    content = re.sub(r"'(\d+)': '([^']*)\?", r"'\1': '\2级'", content)
    
    # 修复校区相关的字符串
    content = re.sub(r"'(\d+)': '([^']*)\?,", r"'\1': '\2区',", content)
    content = re.sub(r"'(\d+)': '([^']*)\?", r"'\1': '\2区'", content)
    
    # 手动修复已知的问题字符串
    replacements = {
        "'主校?": "'主校区'",
        "'分校?": "'分校区'", 
        "'新校?": "'新校区'",
        "年?": "年级",
        "编?": "编码",
        "信?": "信息",
        "权?": "权限",
        "?": "",  # 删除剩余的问号
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("所有字符串问题修复完成")

if __name__ == "__main__":
    fix_all_strings()