#!/usr/bin/env python3
"""
重新编码文件为UTF-8
"""

import codecs

def reencode_file():
    file_path = "backend/routes/v2/academic/students.py"
    
    try:
        # 尝试用UTF-8读取
        with codecs.open(file_path, 'r', 'utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        # 如果UTF-8失败，尝试用GBK读取
        try:
            with codecs.open(file_path, 'r', 'gbk') as f:
                content = f.read()
        except UnicodeDecodeError:
            # 如果GBK也失败，尝试用latin-1读取
            with codecs.open(file_path, 'r', 'latin-1') as f:
                content = f.read()
    
    # 用UTF-8重新保存
    with codecs.open(file_path, 'w', 'utf-8') as f:
        f.write(content)
    
    print("文件重新编码为UTF-8完成")

if __name__ == "__main__":
    reencode_file()