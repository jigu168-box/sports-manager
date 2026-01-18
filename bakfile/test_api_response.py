import sqlite3
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查看谢蕙宁的完整体测记录
cursor.execute("""
    SELECT pt.*, s.real_name
    FROM physical_tests pt 
    JOIN students s ON pt.student_id = s.id 
    WHERE s.real_name = '谢蕙宁'
""")
columns = [desc[0] for desc in cursor.description]
row = cursor.fetchone()
if row:
    for col, val in zip(columns, row):
        print(f'{col}: {val}')
