#!/usr/bin/env python3
"""
检查所有四年级班级的体测记录情况
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 所有四年级班级统计 ===\n")

# 获取所有四年级班级
cursor.execute("""
    SELECT id, class_name, class_code, grade
    FROM classes
    WHERE grade = '四年级'
    ORDER BY class_name
""")

classes = cursor.fetchall()
print(f"四年级班级数: {len(classes)}\n")

total_duplicates = 0

for class_id, class_name, class_code, grade in classes:
    # 统计该班级的学生数
    cursor.execute("""
        SELECT COUNT(DISTINCT s.id)
        FROM students s
        JOIN student_class_relations scr ON s.id = scr.student_id
        WHERE scr.class_id = ? AND scr.is_current = 1
    """, (class_id,))
    
    student_count = cursor.fetchone()[0]
    
    # 统计体测记录数
    cursor.execute("""
        SELECT COUNT(*)
        FROM physical_tests
        WHERE class_id = ?
    """, (class_id,))
    
    test_count = cursor.fetchone()[0]
    
    # 统计有体测记录的学生数（去重）
    cursor.execute("""
        SELECT COUNT(DISTINCT student_id)
        FROM physical_tests
        WHERE class_id = ?
    """, (class_id,))
    
    tested_student_count = cursor.fetchone()[0]
    
    # 查找有多条记录的学生
    cursor.execute("""
        SELECT COUNT(DISTINCT student_id)
        FROM (
            SELECT student_id, COUNT(*) as cnt
            FROM physical_tests
            WHERE class_id = ?
            GROUP BY student_id
            HAVING cnt > 1
        )
    """, (class_id,))
    
    duplicate_count = cursor.fetchone()[0]
    
    status = "⚠️" if duplicate_count > 0 else "✓"
    print(f"{status} {class_name} (ID: {class_id})")
    print(f"   学生总数: {student_count}人, 体测记录: {test_count}条, 已测学生: {tested_student_count}人, 重复记录学生: {duplicate_count}人")
    
    if duplicate_count > 0:
        total_duplicates += duplicate_count
        # 列出重复记录的学生
        cursor.execute("""
            SELECT 
                s.real_name,
                s.student_no,
                COUNT(*) as record_count,
                GROUP_CONCAT(pt.test_date) as test_dates,
                GROUP_CONCAT(pt.id) as test_ids
            FROM physical_tests pt
            JOIN students s ON pt.student_id = s.id
            WHERE pt.class_id = ?
            GROUP BY pt.student_id
            HAVING COUNT(*) > 1
            ORDER BY record_count DESC
        """, (class_id,))
        
        duplicates = cursor.fetchall()
        for name, student_no, count, dates, ids in duplicates:
            print(f"      - {name} ({student_no}): {count}条记录, 日期: {dates}, ID: {ids}")
    
    print()

if total_duplicates > 0:
    print(f"\n⚠️ 总计发现 {total_duplicates} 个学生有重复的体测记录")
else:
    print("\n✓ 所有四年级班级都没有重复的体测记录")

conn.close()
