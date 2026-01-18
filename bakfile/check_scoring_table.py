import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 查看表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("=== 数据库表 ===")
for table in tables:
    print(table[0])

print("\n=== 查看national_standard_items表结构 ===")
cursor.execute("PRAGMA table_info(national_standard_items)")
columns = cursor.fetchall()
for col in columns:
    print(f"{col[1]}: {col[2]}")

print("\n=== 查看一条评分标准示例（五年级男生肺活量）===")
cursor.execute("""
    SELECT item_code, item_name, grade, gender, scoring_table 
    FROM national_standard_items 
    WHERE grade='小学五年级' AND gender='男' AND item_code='vital_capacity'
    LIMIT 1
""")
row = cursor.fetchone()
if row:
    print(f"项目代码: {row[0]}")
    print(f"项目名称: {row[1]}")
    print(f"年级: {row[2]}")
    print(f"性别: {row[3]}")
    print(f"评分表: {row[4]}")
    
    # 解析JSON
    if row[4]:
        scoring_table = json.loads(row[4])
        print("\n解析后的评分表:")
        for score in sorted([int(k) for k in scoring_table.keys()], reverse=True):
            print(f"  {score}分: {scoring_table[str(score)]}")

conn.close()
