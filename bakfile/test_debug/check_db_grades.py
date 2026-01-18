#!/usr/bin/env python3
"""检查数据库中的年级数据"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查询所有不同的年级
cursor.execute("SELECT DISTINCT grade, class_name FROM classes ORDER BY id")
rows = cursor.fetchall()

print("数据库中的年级和班级名称:")
for grade, class_name in rows:
    print(f"  年级: '{grade}' | 班级: '{class_name}'")

conn.close()
