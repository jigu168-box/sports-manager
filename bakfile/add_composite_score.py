"""
添加综合分字段并更新现有数据
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 1. 添加新字段（如果不存在）
try:
    cursor.execute('ALTER TABLE physical_tests ADD COLUMN bonus_score FLOAT DEFAULT 0')
    print('添加 bonus_score 字段成功')
except:
    print('bonus_score 字段已存在')

try:
    cursor.execute('ALTER TABLE physical_tests ADD COLUMN composite_score FLOAT')
    print('添加 composite_score 字段成功')
except:
    print('composite_score 字段已存在')

conn.commit()

def calculate_bonus_for_primary(skip_rope, grade, gender):
    """计算小学生跳绳加分"""
    if not skip_rope:
        return 0
    
    # 各年级满分标准（根据国家标准）
    excellent_standards = {
        '一年级': {'male': 109, 'female': 117},
        '二年级': {'male': 117, 'female': 127},
        '三年级': {'male': 126, 'female': 139},
        '四年级': {'male': 137, 'female': 149},
        '五年级': {'male': 148, 'female': 158},
        '六年级': {'male': 157, 'female': 166},
    }
    
    if grade not in excellent_standards:
        return 0
    
    gender_key = 'male' if gender == 'male' else 'female'
    excellent = excellent_standards[grade].get(gender_key, 0)
    
    if skip_rope <= excellent:
        return 0
    
    extra = skip_rope - excellent
    
    # 加分表：每2次加1分，最高20分
    bonus_table = {40: 20, 38: 19, 36: 18, 34: 17, 32: 16, 30: 15, 28: 14, 26: 13, 24: 12, 22: 11,
                   20: 10, 18: 9, 16: 8, 14: 7, 12: 6, 10: 5, 8: 4, 6: 3, 4: 2, 2: 1}
    
    for threshold, bonus in sorted(bonus_table.items(), reverse=True):
        if extra >= threshold:
            return bonus
    return 0

# 2. 获取所有体测记录并更新综合分
cursor.execute('''
    SELECT pt.id, pt.student_id, s.gender, c.grade,
           pt.skip_rope, pt.total_score
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE pt.test_date IS NOT NULL
''')

records = cursor.fetchall()
print(f'找到 {len(records)} 条体测记录')

updated = 0
for record in records:
    test_id = record[0]
    gender = record[2]
    grade = record[3]
    skip_rope = record[4]
    total_score = record[5] or 0
    
    # 计算加分
    bonus = calculate_bonus_for_primary(skip_rope, grade, gender)
    composite = total_score + bonus
    
    # 更新数据库
    cursor.execute('''
        UPDATE physical_tests 
        SET bonus_score = ?, composite_score = ?
        WHERE id = ?
    ''', (bonus, composite, test_id))
    updated += 1

conn.commit()
print(f'更新了 {updated} 条记录')

# 验证
cursor.execute("SELECT real_name, total_score, bonus_score, composite_score FROM physical_tests pt JOIN students s ON pt.student_id = s.id WHERE s.real_name IN ('井嘉雨', '谢蕙宁', '胡依珊')")
for row in cursor.fetchall():
    print(f'{row[0]}: 标准分={row[1]}, 加分={row[2]}, 综合分={row[3]}')

conn.close()
