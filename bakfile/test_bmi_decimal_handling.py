#!/usr/bin/env python3
"""
测试身高体重小数处理的一致性
"""
import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== BMI小数处理测试 ===\n")

# 测试几个学生的BMI计算
cursor.execute("""
    SELECT s.real_name, c.grade, s.gender, pt.height, pt.weight
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE pt.height IS NOT NULL AND pt.weight IS NOT NULL
    LIMIT 5
""")

print("学生\t\t年级\t身高(cm)\t体重(kg)\tBMI计算")
print("-" * 80)

for row in cursor.fetchall():
    name, grade, gender, height, weight = row
    
    # 后端计算方式（直接使用数据库值）
    bmi_backend = weight / ((height / 100) ** 2)
    
    # 前端计算方式（先保留一位小数）
    h = round(height, 1)
    w = round(weight, 1)
    bmi_frontend = w / ((h / 100) ** 2)
    bmi_frontend = round(bmi_frontend, 1)
    
    # 后端也保留一位小数
    bmi_backend_rounded = round(bmi_backend, 1)
    
    diff = abs(bmi_backend_rounded - bmi_frontend)
    
    print(f"{name}\t{grade}\t{height}\t\t{weight}\t\t后端:{bmi_backend:.4f} 前端:{bmi_frontend:.1f} 差异:{diff:.4f}")

print("\n=== 详细分析 ===\n")

# 测试李浩宇
cursor.execute("""
    SELECT s.real_name, pt.height, pt.weight
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    WHERE s.real_name = '李浩宇'
""")

result = cursor.fetchone()
if result:
    name, height, weight = result
    
    print(f"学生: {name}")
    print(f"身高: {height} cm")
    print(f"体重: {weight} kg")
    print()
    
    # 后端计算（Python）
    print("后端计算（Python）:")
    bmi_backend = weight / ((height / 100) ** 2)
    print(f"  BMI = {weight} / (({height} / 100) ** 2)")
    print(f"  BMI = {weight} / ({height / 100} ** 2)")
    print(f"  BMI = {weight} / {(height / 100) ** 2}")
    print(f"  BMI = {bmi_backend}")
    print(f"  BMI (保留1位小数) = {round(bmi_backend, 1)}")
    print()
    
    # 前端计算（JavaScript模拟）
    print("前端计算（JavaScript模拟）:")
    h = round(height, 1)
    w = round(weight, 1)
    print(f"  h = parseFloat({height}.toFixed(1)) = {h}")
    print(f"  w = parseFloat({weight}.toFixed(1)) = {w}")
    bmi_frontend = w / ((h / 100) ** 2)
    print(f"  BMI = {w} / (({h} / 100) ** 2)")
    print(f"  BMI = {w} / {(h / 100) ** 2}")
    print(f"  BMI = {bmi_frontend}")
    bmi_frontend_rounded = round(bmi_frontend, 1)
    print(f"  BMI (保留1位小数) = {bmi_frontend_rounded}")
    print()
    
    # 比较
    print("比较:")
    print(f"  后端BMI: {round(bmi_backend, 1)}")
    print(f"  前端BMI: {bmi_frontend_rounded}")
    print(f"  是否一致: {'✓' if round(bmi_backend, 1) == bmi_frontend_rounded else '✗'}")

conn.close()

print("\n=== 结论 ===")
print("后端: 直接使用数据库中的身高体重计算BMI，不做额外的小数处理")
print("前端: 先将身高体重保留一位小数，再计算BMI，最后保留一位小数")
print("建议: 统一处理方式，避免前后端计算结果不一致")
