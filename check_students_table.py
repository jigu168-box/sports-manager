#!/usr/bin/env python3
"""
检查学生表结构和数据
"""

import sqlite3

def main():
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()

    print('=== 学生表结构 ===')
    cursor.execute('PRAGMA table_info(students)')
    columns = cursor.fetchall()
    for col in columns:
        nullable = "NULL" if not col[3] else "NOT NULL"
        print(f'{col[1]} ({col[2]}) - {nullable}')

    print('\n=== 学生数据样本 ===')
    cursor.execute('SELECT id, real_name, student_no FROM students LIMIT 5')
    students = cursor.fetchall()
    for student in students:
        print(f'学生ID {student[0]}: {student[1]} ({student[2]})')

    print('\n=== 学生总数 ===')
    cursor.execute('SELECT COUNT(*) FROM students')
    total = cursor.fetchone()[0]
    print(f'总学生数: {total}')

    conn.close()

if __name__ == "__main__":
    main()