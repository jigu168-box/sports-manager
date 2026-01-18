#!/usr/bin/env python3
"""
检查六年级的实际统计数据
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 六年级统计数据 ===\n")

# 查询六年级的所有班级
cursor.execute("""
    SELECT DISTINCT c.id, c.class_name, c.grade
    FROM classes c
    WHERE c.grade = '六年级'
    ORDER BY c.class_name
""")

classes = cursor.fetchall()
print(f"六年级班级数: {len(classes)}")
for class_id, class_name, grade in classes:
    print(f"  - {class_name}")

# 统计六年级所有学生的成绩
cursor.execute("""
    SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN pt.composite_score >= 90 THEN 1 ELSE 0 END) as excellent,
        SUM(CASE WHEN pt.composite_score >= 80 AND pt.composite_score < 90 THEN 1 ELSE 0 END) as good,
        SUM(CASE WHEN pt.composite_score >= 60 AND pt.composite_score < 80 THEN 1 ELSE 0 END) as pass,
        SUM(CASE WHEN pt.composite_score < 60 THEN 1 ELSE 0 END) as fail
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade = '六年级' AND pt.test_date IS NOT NULL
""")

result = cursor.fetchone()
total, excellent, good, pass_count, fail = result

print(f"\n六年级总体统计:")
print(f"  已测总人数: {total}")
print(f"  优秀(≥90分): {excellent}人 ({excellent/total*100:.1f}%)")
print(f"  良好(80-89分): {good}人 ({good/total*100:.1f}%)")
print(f"  及格(60-79分): {pass_count}人 ({pass_count/total*100:.1f}%)")
print(f"  不及格(<60分): {fail}人 ({fail/total*100:.1f}%)")

# 查看具体的分数分布
cursor.execute("""
    SELECT s.real_name, c.class_name, pt.composite_score
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade = '六年级' AND pt.test_date IS NOT NULL
    ORDER BY pt.composite_score DESC
    LIMIT 10
""")

print(f"\n六年级前10名:")
for i, (name, class_name, score) in enumerate(cursor.fetchall(), 1):
    print(f"  {i}. {name} ({class_name}): {score}分")

# 查看90分附近的学生
cursor.execute("""
    SELECT s.real_name, c.class_name, pt.composite_score
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade = '六年级' AND pt.test_date IS NOT NULL
    AND pt.composite_score >= 88 AND pt.composite_score <= 92
    ORDER BY pt.composite_score DESC
""")

print(f"\n六年级88-92分区间的学生:")
for name, class_name, score in cursor.fetchall():
    level = "优秀" if score >= 90 else "良好"
    print(f"  {name} ({class_name}): {score}分 [{level}]")

# 验证优秀率计算
print(f"\n验证计算:")
print(f"  优秀率 = {excellent} / {total} × 100% = {excellent/total*100:.1f}%")
print(f"  良好率 = {good} / {total} × 100% = {good/total*100:.1f}%")

# 如果优秀率是48.6%，反推优秀人数
expected_excellent = round(total * 48.6 / 100)
print(f"\n如果优秀率是48.6%:")
print(f"  应该有 {total} × 48.6% = {expected_excellent}人优秀")
print(f"  实际有 {excellent}人优秀")
print(f"  差异: {excellent - expected_excellent}人")

conn.close()
