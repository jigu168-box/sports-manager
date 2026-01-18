#!/usr/bin/env python3
"""
检查physical_tests表是否有composite_score列
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 获取表结构
cursor.execute("PRAGMA table_info(physical_tests)")
columns = cursor.fetchall()

print("=== physical_tests 表结构 ===\n")
print(f"{'序号':<5} {'列名':<25} {'类型':<15} {'非空':<5} {'默认值':<10}")
print("-" * 70)

for col in columns:
    cid, name, type_, notnull, default, pk = col
    print(f"{cid:<5} {name:<25} {type_:<15} {notnull:<5} {str(default):<10}")

# 检查是否有composite_score列
has_composite = any(col[1] == 'composite_score' for col in columns)
print(f"\n{'✓' if has_composite else '✗'} composite_score列{'存在' if has_composite else '不存在'}")

# 如果存在，查看一些样本数据
if has_composite:
    print("\n=== 样本数据（前5条） ===\n")
    cursor.execute("""
        SELECT 
            s.real_name,
            pt.total_score,
            pt.composite_score,
            CASE 
                WHEN pt.composite_score >= 90 THEN '优秀'
                WHEN pt.composite_score >= 80 THEN '良好'
                WHEN pt.composite_score >= 60 THEN '及格'
                ELSE '不及格'
            END as grade
        FROM physical_tests pt
        JOIN students s ON pt.student_id = s.id
        WHERE pt.test_date IS NOT NULL
        ORDER BY pt.composite_score DESC
        LIMIT 5
    """)
    
    print(f"{'姓名':<10} {'标准分':<10} {'综合分':<10} {'等级':<10}")
    print("-" * 45)
    for row in cursor.fetchall():
        name, total, composite, grade = row
        print(f"{name:<10} {total:<10.1f} {composite:<10.1f} {grade:<10}")

conn.close()
