#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("数据库中所有年级的测试项目统计")
print("=" * 80)

cursor.execute("""
    SELECT grade, gender, COUNT(*) as item_count 
    FROM national_standard_items 
    GROUP BY grade, gender 
    ORDER BY grade, gender
""")

results = cursor.fetchall()
print(f"\n{'年级':<15} | {'性别':<5} | 项目数")
print("-" * 40)
for row in results:
    print(f"{row[0]:<15} | {row[1]:<5} | {row[2]}")

print("\n" + "=" * 80)
print("各年级详细项目列表")
print("=" * 80)

cursor.execute("""
    SELECT grade, gender, item_name, item_type, unit, weight
    FROM national_standard_items 
    ORDER BY grade, gender, sort_order
""")

results = cursor.fetchall()
current_key = None
for row in results:
    key = (row[0], row[1])
    if key != current_key:
        print(f"\n【{row[0]} - {row[1]}】")
        print("-" * 60)
        current_key = key
    print(f"  {row[2]:<12} | {row[3]:<10} | {row[4]:<8} | 权重:{row[5]}%")

conn.close()
