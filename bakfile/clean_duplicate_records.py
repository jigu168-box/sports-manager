#!/usr/bin/env python3
"""
清理重复的体测记录，每个学生只保留最新的一条
"""
import sqlite3
from datetime import datetime

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 清理重复体测记录 ===\n")

# 查找所有有重复记录的学生
cursor.execute("""
    SELECT 
        student_id,
        COUNT(*) as record_count
    FROM physical_tests
    GROUP BY student_id
    HAVING COUNT(*) > 1
""")

duplicates = cursor.fetchall()
print(f"发现 {len(duplicates)} 个学生有重复记录\n")

if len(duplicates) == 0:
    print("✓ 没有重复记录需要清理")
    conn.close()
    exit()

total_deleted = 0

for student_id, record_count in duplicates:
    # 获取该学生的所有记录，按日期和ID排序
    cursor.execute("""
        SELECT 
            pt.id,
            pt.test_date,
            pt.created_at,
            s.real_name
        FROM physical_tests pt
        JOIN students s ON pt.student_id = s.id
        WHERE pt.student_id = ?
        ORDER BY pt.test_date DESC, pt.id DESC
    """, (student_id,))
    
    records = cursor.fetchall()
    student_name = records[0][3] if records else "未知"
    
    # 保留第一条（最新的），删除其他的
    keep_id = records[0][0]
    delete_ids = [r[0] for r in records[1:]]
    
    print(f"学生: {student_name} (ID: {student_id})")
    print(f"  总记录数: {record_count}")
    print(f"  保留记录: ID={keep_id}, 日期={records[0][1]}")
    print(f"  删除记录: {delete_ids}")
    
    # 删除旧记录
    for delete_id in delete_ids:
        cursor.execute("DELETE FROM physical_tests WHERE id = ?", (delete_id,))
        total_deleted += 1
    
    print()

# 提交更改
conn.commit()

print(f"\n✓ 清理完成，共删除 {total_deleted} 条重复记录")

# 验证结果
cursor.execute("""
    SELECT 
        COUNT(*) as total_records,
        COUNT(DISTINCT student_id) as unique_students
    FROM physical_tests
""")

total, unique = cursor.fetchone()
print(f"\n验证结果:")
print(f"  总记录数: {total}")
print(f"  唯一学生数: {unique}")

if total == unique:
    print(f"  ✓ 每个学生只有一条记录")
else:
    print(f"  ⚠️ 仍有 {total - unique} 条重复记录")

conn.close()
