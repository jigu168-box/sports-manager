#!/usr/bin/env python3
"""
验证李浩宇和王哈图的成绩
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

students = ['李浩宇', '王哈图']

for name in students:
    cursor.execute("""
        SELECT s.real_name, c.grade, s.gender,
               pt.height, pt.weight, pt.total_score, pt.composite_score
        FROM physical_tests pt
        JOIN students s ON pt.student_id = s.id
        JOIN classes c ON pt.class_id = c.id
        WHERE s.real_name = ?
    """, (name,))
    
    result = cursor.fetchone()
    if result:
        real_name, grade, gender, height, weight, total_score, composite_score = result
        bmi = weight / ((height/100)**2) if height and weight else None
        
        print(f"\n=== {real_name} ===")
        print(f"年级: {grade}")
        print(f"性别: {'男' if gender == 'male' else '女'}")
        print(f"身高: {height}cm")
        print(f"体重: {weight}kg")
        print(f"BMI: {bmi:.1f}" if bmi else "BMI: N/A")
        print(f"标准分: {total_score}")
        print(f"综合分: {composite_score}")

conn.close()
