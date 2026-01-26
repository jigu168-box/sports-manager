import sqlite3

conn = sqlite3.connect('sports_teaching.db')
c = conn.cursor()

# 更新赛程8状态为completed
c.execute("UPDATE schedules SET status = 'completed' WHERE id = 8")
conn.commit()

print("赛程8状态已更新为completed")

# 验证
c.execute("SELECT id, status FROM schedules WHERE id = 8")
r = c.fetchone()
print(f"验证: 赛程{r[0]}状态={r[1]}")

conn.close()
