#!/usr/bin/env python3
"""测试汉字排序"""
import sys
sys.path.insert(0, 'sports-api')

from utils.chinese_sort import sort_by_class_name, extract_chinese_number

# 测试数据
test_classes = [
    {'name': '三年级1班'},
    {'name': '一年级1班'},
    {'name': '二年级1班'},
    {'name': '一年级2班'},
    {'name': '四年级1班'},
    {'name': '五年级1班'},
    {'name': '六年级1班'},
    {'name': '七年级1班'},
    {'name': '八年级1班'},
    {'name': '九年级1班'},
]

print("排序前:")
for c in test_classes:
    num = extract_chinese_number(c['name'])
    print(f"  {c['name']} -> {num}")

print("\n排序后:")
sorted_classes = sort_by_class_name(test_classes, 'name')
for c in sorted_classes:
    num = extract_chinese_number(c['name'])
    print(f"  {c['name']} -> {num}")
