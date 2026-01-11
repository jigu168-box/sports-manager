#!/usr/bin/env python3
"""
测试backend数据库的JOIN查询
"""

import sqlite3

def main():
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()

    print('=== 测试JOIN查询（正确的数据库）===')
    for class_id in [1, 2, 3, 4, 5]:
        # 原始查询
        cursor.execute('SELECT COUNT(*) FROM student_class_relations WHERE class_id = ? AND is_current = 1', (class_id,))
        original_count = cursor.fetchone()[0]
        
        # JOIN查询
        cursor.execute('''
        SELECT COUNT(*) 
        FROM student_class_relations scr
        JOIN students s ON scr.student_id = s.id
        WHERE scr.class_id = ? AND scr.is_current = 1 AND s.status = "active"
        ''', (class_id,))
        join_count = cursor.fetchone()[0]
        
        print(f'班级{class_id}: 原始={original_count}, JOIN={join_count}')

    print('\n=== 检查重复关系 ===')
    cursor.execute('''
    SELECT student_id, class_id, COUNT(*) as count
    FROM student_class_relations 
    WHERE is_current = 1
    GROUP BY student_id, class_id
    HAVING COUNT(*) > 1
    ORDER BY count DESC
    LIMIT 10
    ''')
    duplicates = cursor.fetchall()
    
    if duplicates:
        print('发现重复关系:')
        for dup in duplicates:
            print(f'  学生{dup[0]} -> 班级{dup[1]}: {dup[2]} 条重复关系')
    else:
        print('没有发现重复关系')

    conn.close()

if __name__ == "__main__":
    main()