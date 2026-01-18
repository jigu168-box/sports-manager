#!/usr/bin/env python3
"""
测试统计仪表盘API
验证 /api/sports/tests/statistics 接口返回的数据格式
"""
import requests
import json

# 首先登录获取token
login_url = "http://localhost:8000/api/auth/login"
login_data = {
    "username": "admin",
    "password": "admin123"
}

print("=== 登录获取Token ===")
try:
    response = requests.post(login_url, json=login_data)
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        print(f"登录成功，获取到token")
    else:
        print(f"登录失败: {response.status_code}")
        print(response.text)
        exit(1)
except Exception as e:
    print(f"登录异常: {e}")
    exit(1)

# 测试统计API
print("\n=== 测试统计API ===")
stats_url = "http://localhost:8000/api/sports/tests/statistics"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(stats_url, headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n返回数据结构:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        # 验证数据结构
        print("\n=== 数据结构验证 ===")
        
        if "summary" in data:
            print("✓ summary 字段存在")
            summary = data["summary"]
            expected_fields = ["totalStudents", "testedStudents", "averageScore", 
                            "excellentRate", "goodRate", "passRate", "failRate"]
            for field in expected_fields:
                if field in summary:
                    print(f"  ✓ summary.{field}: {summary[field]}")
                else:
                    print(f"  ✗ summary.{field} 缺失")
        else:
            print("✗ summary 字段缺失")
        
        if "charts" in data:
            print("✓ charts 字段存在")
            charts = data["charts"]
            expected_charts = ["scoreDistribution", "gradeDistribution", 
                            "gradeComparison", "genderComparison", "itemAnalysis"]
            for chart in expected_charts:
                if chart in charts:
                    print(f"  ✓ charts.{chart}: {len(charts[chart])} 条数据")
                else:
                    print(f"  ✗ charts.{chart} 缺失")
        else:
            print("✗ charts 字段缺失")
            
    else:
        print(f"请求失败: {response.text}")
        
except Exception as e:
    print(f"请求异常: {e}")

# 测试带年级筛选的统计API
print("\n=== 测试带年级筛选的统计API ===")
stats_url_grade = "http://localhost:8000/api/sports/tests/statistics?grade=六年级"

try:
    response = requests.get(stats_url_grade, headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"六年级统计数据:")
        if "summary" in data:
            print(f"  测试人数: {data['summary'].get('testedStudents', 0)}")
            print(f"  平均分: {data['summary'].get('averageScore', 0)}")
            print(f"  优秀率: {data['summary'].get('excellentRate', 0)}%")
    else:
        print(f"请求失败: {response.text}")
        
except Exception as e:
    print(f"请求异常: {e}")

print("\n=== 测试完成 ===")
