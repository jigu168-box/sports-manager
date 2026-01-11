#!/usr/bin/env python3
"""
简单修复编码问题
"""

def simple_fix():
    file_path = "backend/routes/v2/academic/students.py"
    
    # 读取文件
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # 只修复最关键的问题
    content = content.replace('，', ', ')  # 中文逗号
    content = content.replace('？', '?')   # 中文问号
    content = content.replace('。', '.')   # 中文句号
    content = content.replace('：', ':')   # 中文冒号
    content = content.replace('（', '(')   # 中文左括号
    content = content.replace('）', ')')   # 中文右括号
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("简单编码修复完成")

if __name__ == "__main__":
    simple_fix()