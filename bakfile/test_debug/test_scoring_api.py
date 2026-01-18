#!/usr/bin/env python3
"""测试评分标准API"""
import requests
import json

BASE_URL = "http://localhost:8002/api"

print("测试国家标准API...")
print("=" * 60)

# 1. 获取激活版本
print("\n1. 获取激活版本:")
response = requests.get(f"{BASE_URL}/national-standards/versions/active")
if response.status_code == 200:
    data = response.json()
    version = data.get('data', {})
    print(f"   版本: {version.get('version_name')}")
    print(f"   版本代码: {version.get('version_code')}")
    version_id = version.get('id')
else:
    print(f"   错误: {response.status_code}")
    exit(1)

# 2. 获取测试项目
print(f"\n2. 获取版本 {version_id} 的测试项目:")
response = requests.get(f"{BASE_URL}/national-standards/versions/{version_id}/items")
if response.status_code == 200:
    data = response.json()
    items = data.get('data', [])
    print(f"   总项目数: {len(items)}")
    
    # 统计有评分标准的项目
    items_with_criteria = [item for item in items if item.get('scoring_criteria')]
    print(f"   有评分标准: {len(items_with_criteria)}")
    
    # 显示小学一年级男生的项目
    grade_items = [item for item in items if item['grade'] == '小学一年级' and item['gender'] == '男']
    print(f"\n   小学一年级男生项目 ({len(grade_items)}项):")
    for item in sorted(grade_items, key=lambda x: x['sort_order']):
        criteria = item.get('scoring_criteria', {})
        excellent = criteria.get('excellent', {}).get('value', '-') if criteria else '-'
        print(f"     {item['item_name']} ({item['unit']}) - 权重{item['weight']}% - 优秀: {excellent}")
else:
    print(f"   错误: {response.status_code}")
    print(f"   响应: {response.text}")

print("\n" + "=" * 60)
print("测试完成！")
