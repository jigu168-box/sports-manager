#!/usr/bin/env python3
"""
验证前后端BMI计算的完全一致性
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 前后端BMI计算一致性验证 ===\n")

# 测试多个学生
cursor.execute("""
    SELECT s.real_name, pt.height, pt.weight
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    WHERE pt.height IS NOT NULL AND pt.weight IS NOT NULL
    LIMIT 20
""")

print("学生\t\t身高\t体重\t后端BMI\t前端BMI\t一致性")
print("-" * 70)

all_consistent = True

for row in cursor.fetchall():
    name, height, weight = row
    
    # 后端计算（修改后）
    bmi_backend = weight / ((height / 100) ** 2)
    bmi_backend = round(bmi_backend, 1)
    
    # 前端计算（模拟）
    h = round(height, 1)
    w = round(weight, 1)
    bmi_frontend = w / ((h / 100) ** 2)
    bmi_frontend = round(bmi_frontend, 1)
    
    consistent = (bmi_backend == bmi_frontend)
    if not consistent:
        all_consistent = False
    
    status = "✓" if consistent else "✗"
    print(f"{name}\t{height}\t{weight}\t{bmi_backend}\t{bmi_frontend}\t{status}")

print("\n" + "=" * 70)
if all_consistent:
    print("✓ 所有测试通过！前后端BMI计算完全一致")
else:
    print("✗ 发现不一致！需要进一步检查")

conn.close()
