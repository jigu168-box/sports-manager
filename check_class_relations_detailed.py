#!/usr/bin/env python3
"""
详细检查班级和学生关系数据
"""

import sqlite3

def main():
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()

    print('=== 现有班级 ===')
    cursor.execute('SELECT id, class_name, class_code FROM classes WHERE status = "active" ORDER BY id')
    classes = cursor.fetchall()
    for cls in classes:
        print(f'班级ID {cls[0]}: {cls[1]} ({cls[2]})')

    print('\n=== StudentClassRelation中的class_id分布 ===')
    cursor.execute('SELECT class_id, COUNT(*) as count FROM student_class_relations WHERE is_current = 1 GROUP BY class_id ORDER BY count DESC')
    relations = cursor.fetchall()
    for rel in relations:
        print(f'class_id {rel[0]}: {rel[1]} 条关系')

    print('\n=== 有效的学生-班级关系 ===')
    cursor.execute('''
    SELECT c.id, c.class_name, COUNT(scr.student_id) as student_count
    FROM classes c
    LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
    WHERE c.status = "active"
    GROUP BY c.id, c.class_name
    ORDER BY c.id
    ''')
    valid_relations = cursor.fetchall()
    for rel in valid_relations:
        print(f'班级 {rel[1]} (ID: {rel[0]}): {rel[2]} 个学生')

    print('\n=== 学生表中的class_id分布 ===')
    cursor.execute('SELECT class_id, COUNT(*) as count FROM students WHERE class_id IS NOT NULL GROUP BY class_id ORDER BY count DESC')
    student_classes = cursor.fetchall()
    for sc in student_classes:
        print(f'学生表中class_id {sc[0]}: {sc[1]} 个学生')

    conn.close()

if __name__ == "__main__":
    main()