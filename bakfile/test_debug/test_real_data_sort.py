#!/usr/bin/env python3
"""测试真实数据排序"""
import sys
sys.path.insert(0, 'sports-api')

from utils.chinese_sort import extract_chinese_number

# 模拟真实数据
class MockClass:
    def __init__(self, grade, class_name):
        self.grade = grade
        self.class_name = class_name

test_data = [
    MockClass('三年级', '主校区2班'),
    MockClass('一年级', '主校区2班'),
    MockClass('一年级', '主校区1班'),
    MockClass('二年级', '主校区2班'),
]

print("排序前:")
for c in test_data:
    print(f"  {c.grade} - {c.class_name}")

# 使用新的排序逻辑
sorted_data = sorted(test_data, key=lambda x: (
    extract_chinese_number(x.grade or ''),
    x.class_name or ''
))

print("\n排序后:")
for c in sorted_data:
    num = extract_chinese_number(c.grade)
    print(f"  {c.grade} ({num}) - {c.class_name}")
