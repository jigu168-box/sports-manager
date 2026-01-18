import sqlite3
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()
cursor.execute("""
    SELECT s.real_name, s.gender, pt.skip_rope, pt.total_score
    FROM physical_tests pt 
    JOIN students s ON pt.student_id = s.id 
    WHERE s.real_name IN ('井嘉雨', '谢蕙宁', '胡依珊')
""")
for row in cursor.fetchall():
    name, gender, skip_rope, total_score = row
    print(f'{name}: 性别={gender}, 跳绳={skip_rope}, 标准分={total_score}')
    
    # 二年级女生满分标准是127
    if skip_rope and skip_rope > 127:
        extra = skip_rope - 127
        print(f'  额外跳绳次数: {extra}')
