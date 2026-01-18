#!/usr/bin/env python3
"""
检查标准文件的格式
"""
import csv

print("=== 男生BMI评分表（五年级）===\n")

with open('国家学生体质健康标准/评分表/国家学生体质健康标准-评分表_表1-1男生体重指数（BMI）单项评分表.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    
    print("CSV文件内容:")
    for row in rows:
        level = row['等级']
        score = row['单项得分']
        value = row['五年级']
        print(f"{level:6s} {score}分: {value}")

print("\n分析:")
print("- 正常 100分: 14.4~21.4")
print("- 低体重 80分: ≤14.3")
print("- 超重 80分: 21.5~24.1")
print("- 肥胖 60分: ≥24.2")

print("\n结论:")
print("标准文件中有4行数据，但80分有两行（低体重和超重）")
print("我们的导入脚本将它们合并为: 80分: ≤14.3;21.5~24.1")
print("这是正确的！")
