#!/usr/bin/env python3
"""测试六年级统计数据"""
from database import SessionLocal
from crud import physical_test_crud

db = SessionLocal()

# 测试六年级统计
print("=" * 50)
print("测试六年级统计数据")
print("=" * 50)

stats = physical_test_crud.get_overview_statistics(db, grade="六年级")

print(f"已测: {stats.get('tested', 0)}")
print(f"总人数: {stats.get('totalStudents', 0)}")
print(f"优秀率: {stats.get('excellentRate', 0)}%")
print(f"良好率: {stats.get('goodRate', 0)}%")
print(f"及格率: {stats.get('passRate', 0)}%")
print(f"不及格率: {stats.get('failRate', 0)}%")
print(f"等级分布: {stats.get('gradeDistribution', {})}")

# 测试全校统计
print("\n" + "=" * 50)
print("全校统计数据")
print("=" * 50)

stats_all = physical_test_crud.get_overview_statistics(db)
print(f"已测: {stats_all.get('tested', 0)}")
print(f"总人数: {stats_all.get('totalStudents', 0)}")
print(f"优秀率: {stats_all.get('excellentRate', 0)}%")

db.close()
