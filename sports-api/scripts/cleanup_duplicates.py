import sqlite3

conn = sqlite3.connect('sports_teaching.db')
c = conn.cursor()

# 删除重复的成绩记录（ID 9,10,11,12 是 provisional 状态的重复记录）
duplicate_ids = [9, 10, 11, 12]
c.execute('DELETE FROM results WHERE id IN (9, 10, 11, 12)')
conn.commit()

print(f'已删除 {c.rowcount} 条重复成绩记录')

# 验证剩余记录
c.execute('SELECT id, schedule_id, student_name, performance, status FROM results ORDER BY id')
rows = c.fetchall()
print('\n剩余成绩记录:')
for r in rows:
    print(f'  ID:{r[0]} 赛程:{r[1]} {r[2]} {r[3]} {r[4]}')

conn.close()
