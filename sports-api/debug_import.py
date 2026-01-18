#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试导入问题 - 检查数据库中学生数据的班级信息
"""

import sqlite3
import os

db_path = 'sports_teaching.db'
print(f'数据库路径: {db_path}')
print(f'文件存在: {os.path.exists(db_path)}')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查学生数量
cursor.execute('SELECT COUNT(*) FROM students')
student_count = cursor.fetchone()[0]
print(f'\n学生总数: {student_count}')

# 检查班级数量
cursor.execute('SELECT COUNT(*) FROM classes')
class_count = cursor.fetchone()[0]
print(f'班级总数: {class_count}')

# 检查学生-班级关联数量
cursor.execute('SELECT COUNT(*) FROM student_class_relations')
relation_count = cursor.fetchone()[0]
print(f'学生-班级关联数: {relation_count}')

# 查看前10个学生的完整数据
print('\n前10个学生的完整数据:')
cursor.execute('SELECT * FROM students LIMIT 10')
columns = [description[0] for description in cursor.description]
print(f'列名: {columns}')
for row in cursor.fetchall():
    print(f'\n学生数据:')
    for i, col in enumerate(columns):
        print(f'  {col}: {row[i]}')

conn.close()
