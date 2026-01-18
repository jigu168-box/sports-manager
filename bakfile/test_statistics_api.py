#!/usr/bin/env python3
"""
测试statistics/overview API端点
"""
import requests

# 测试六年级的统计
print("=== 测试六年级统计API ===\n")

url = "http://localhost:8000/api/v2/sports/tests/statistics/overview?grade=六年级"

try:
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n返回数据:")
        print(f"  success: {data.get('success')}")
        
        if 'data' in data:
            stats = data['data']
            print(f"  已测: {stats.get('tested')}")
            print(f"  优秀率: {stats.get('excellentRate')}%")
            print(f"  良好率: {stats.get('goodRate')}%")
            
            if 'gradeDistribution' in stats:
                dist = stats['gradeDistribution']
                print(f"\n  等级分布:")
                print(f"    优秀: {dist.get('优秀', 0)}人")
                print(f"    良好: {dist.get('良好', 0)}人")
                print(f"    及格: {dist.get('及格', 0)}人")
                print(f"    不及格: {dist.get('不及格', 0)}人")
    else:
        print(f"错误: {response.text}")
        
except Exception as e:
    print(f"请求失败: {e}")
    print("\n提示: 请确保后端服务正在运行（端口8000）")
