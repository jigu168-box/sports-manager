#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('backend/sports_teaching.db')
cursor = conn.cursor()

print('=== 检查当前班级名称数据 ===')
cursor.execute('SELECT id, class_name, class_code FROM classes LIMIT 5')
for row in cursor.fetchall():
    print(f'班级ID {row[0]}: class_name="{row[1]}", class_code="{row[2]}"')

conn.close()