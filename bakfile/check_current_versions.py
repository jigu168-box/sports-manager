#!/usr/bin/env python3
"""
检查当前版本情况
"""
import sqlite3

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=== 当前版本情况 ===\n")

# 1. 评分标准数据的version_id分布
print("1. 评分标准数据 (national_standard_items):")
cursor.execute('SELECT version_id, COUNT(*) FROM national_standard_items GROUP BY version_id')
items_versions = cursor.fetchall()
for row in items_versions:
    print(f"   version_id={row[0]}: {row[1]}条记录")

# 2. 版本表中的版本记录
print("\n2. 版本表 (national_standard_versions):")
cursor.execute('SELECT id, version_name, is_default FROM national_standard_versions')
version_records = cursor.fetchall()
if version_records:
    for row in version_records:
        default_mark = " [默认]" if row[2] else ""
        print(f"   ID={row[0]}: {row[1]}{default_mark}")
else:
    print("   (空)")

print("\n=== 分析 ===\n")

if len(items_versions) == 1 and len(version_records) == 1:
    print("✓ 系统中只有一个版本")
    print(f"  - 评分数据使用: version_id={items_versions[0][0]}")
    print(f"  - 版本表记录: id={version_records[0][0]} ({version_records[0][1]})")
    
    if items_versions[0][0] == version_records[0][0]:
        print("\n✓ 版本ID匹配，系统配置正确！")
    else:
        print(f"\n✗ 版本ID不匹配！")
        print(f"  评分数据: version_id={items_versions[0][0]}")
        print(f"  版本表: id={version_records[0][0]}")
else:
    print(f"系统中有 {len(items_versions)} 个版本的评分数据")
    print(f"版本表中有 {len(version_records)} 条版本记录")

print("\n=== 版本管理的意义 ===\n")
print("版本管理系统的设计目的：")
print("1. 支持多个国家标准版本（如2007版、2014版、2024版）")
print("2. 允许历史数据对比和迁移")
print("3. 支持标准更新时的平滑过渡")
print("\n但目前系统只使用一个版本（2014年修订版），")
print("版本管理功能暂时没有实际用途。")

print("\n=== 简化建议 ===\n")
print("如果确定只使用一个版本，可以考虑：")
print("1. 移除version_id字段，简化数据结构")
print("2. 或保留version_id，为将来扩展预留空间")
print("\n当前建议：保持现状，version_id=2 工作正常")

conn.close()
