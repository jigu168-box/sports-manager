#!/usr/bin/env python3
"""
彻底修复编码问题
"""

import re

def thorough_fix():
    file_path = "backend/routes/v2/academic/students.py"
    
    # 读取文件，替换无效字符
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # 替换所有无效字符
    content = content.replace('�', '')
    
    # 修复中文标点
    replacements = {
        '，': ', ',
        '？': '?',
        '。': '.',
        '：': ':',
        '；': ';',
        '（': '(',
        '）': ')',
        '【': '[',
        '】': ']',
        '《': '<',
        '》': '>',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '…': '...',
        '、': ', ',
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # 修复特定的问题字符串
    content = re.sub(r'年级.*?"', '年级"', content)
    content = re.sub(r'信息.*?"', '信息"', content)
    content = re.sub(r'权限.*?"', '权限"', content)
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("彻底编码修复完成")

if __name__ == "__main__":
    thorough_fix()