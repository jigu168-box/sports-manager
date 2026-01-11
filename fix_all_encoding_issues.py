#!/usr/bin/env python3
"""
全面修复backend/routes/v2/academic/students.py中的编码问题
"""

def fix_all_encoding_issues():
    """全面修复编码问题"""
    
    file_path = "backend/routes/v2/academic/students.py"
    
    # 读取文件内容
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复所有编码问题
    replacements = {
        # 修复中文标点符号
        '、': ', ',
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
        
        # 修复其他编码问题
        '过?': '过滤',
        '滤?': '滤',
        '?': '',  # 删除无效字符
        
        # 修复字符串引号问题
        '"""从班级编码解析简化的班级名称（不包含年级)""': '"""从班级编码解析简化的班级名称(不包含年级)"""',
    }
    
    # 应用替换
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("所有编码问题修复完成")

if __name__ == "__main__":
    fix_all_encoding_issues()