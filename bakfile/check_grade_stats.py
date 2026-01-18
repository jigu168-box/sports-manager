import sqlite3
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查找这几个学生的体测记录
names = ['井嘉雨', '谢蕙宁', '胡依珊']
for name in names:
    cursor.execute('''
        SELECT s.real_name, pt.total_score, c.class_name, c.grade
        FROM students s
        JOIN physical_tests pt ON s.id = pt.student_id
        JOIN classes c ON pt.class_id = c.id
        WHERE s.real_name = ?
    ''', (name,))
    result = cursor.fetchone()
    if result:
        print(f'{result[0]}: 数据库total_score={result[1]}, 班级={result[2]}, 年级={result[3]}')
    else:
        print(f'{name}: 未找到')
