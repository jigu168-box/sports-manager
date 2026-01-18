#!/usr/bin/env python3
"""
检查四年级4班的体测记录情况
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 四年级4班统计 ===\n")

# 获取四年级4班的班级ID
cursor.execute("""
    SELECT id, class_name, class_code
    FROM classes
    WHERE class_name LIKE '%四年级%4班%' OR class_name LIKE '%4班%'
    ORDER BY class_name
""")

classes = cursor.fetchall()
print(f"找到的班级:")
for class_id, class_name, class_code in classes:
    print(f"  ID: {class_id}, 名称: {class_name}, 代码: {class_code}")

if not classes:
    print("未找到四年级4班")
    conn.close()
    exit()

# 使用第一个匹配的班级
class_id = classes[0][0]
class_name = classes[0][1]

print(f"\n使用班级: {class_name} (ID: {class_id})")

# 统计该班级的学生数
cursor.execute("""
    SELECT COUNT(DISTINCT s.id)
    FROM students s
    JOIN student_class_relations scr ON s.id = scr.student_id
    WHERE scr.class_id = ? AND scr.is_current = 1
""", (class_id,))

student_count = cursor.fetchone()[0]
print(f"\n班级学生总数: {student_count}人")

# 统计体测记录数
cursor.execute("""
    SELECT COUNT(*)
    FROM physical_tests
    WHERE class_id = ?
""", (class_id,))

test_count = cursor.fetchone()[0]
print(f"体测记录总数: {test_count}条")

# 统计有体测记录的学生数（去重）
cursor.execute("""
    SELECT COUNT(DISTINCT student_id)
    FROM physical_tests
    WHERE class_id = ?
""", (class_id,))

tested_student_count = cursor.fetchone()[0]
print(f"已测学生数（去重）: {tested_student_count}人")

# 查找有多条记录的学生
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

if duplicates:
    print(f"\n⚠️ 发现 {len(duplicates)} 个学生有多条体测记录:")
    print(f"{'姓名':<10} {'学籍号':<15} {'记录数':<8} {'测试日期':<30} {'记录ID'}")
    print("-" * 90)
    for name, student_no, count, dates, ids in duplicates:
        print(f"{name:<10} {student_no:<15} {count:<8} {dates:<30} {ids}")
else:
    print("\n✓ 没有重复的体测记录")

# 列出所有体测记录
print(f"\n=== 所有体测记录 ===")
cursor.execute("""
    SELECT 
        pt.id,
        s.real_name,
        s.student_no,
        pt.test_date,
        pt.composite_score,
        pt.created_at
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    WHERE pt.class_id = ?
    ORDER BY s.real_name, pt.test_date
""", (class_id,))

records = cursor.fetchall()
print(f"{'记录ID':<8} {'姓名':<10} {'学籍号':<15} {'测试日期':<12} {'综合分':<8} {'创建时间'}")
print("-" * 80)
for record_id, name, student_no, test_date, score, created_at in records:
    print(f"{record_id:<8} {name:<10} {student_no or 'N/A':<15} {test_date or 'N/A':<12} {score or 0:<8.1f} {created_at[:19]}")

conn.close()
