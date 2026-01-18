#!/usr/bin/env python3
"""
测试statistics/overview API端点（带认证）
"""
import requests
import json

# 首先登录获取token
print("=== 登录获取token ===\n")
login_url = "http://localhost:8000/api/auth/login"
login_data = {
    "username": "admin",
    "password": "admin123"
}

try:
    login_response = requests.post(login_url, json=login_data)
    if login_response.status_code == 200:
        token_data = login_response.json()
        access_token = token_data.get("access_token")
        print(f"✓ 登录成功，获取到token")
    else:
        print(f"✗ 登录失败: {login_response.status_code}")
        print(login_response.text)
        exit(1)
except Exception as e:
    print(f"✗ 登录请求失败: {e}")
    exit(1)

# 测试六年级统计API
print("\n=== 测试六年级统计API ===\n")
url = "http://localhost:8000/api/sports/tests/statistics/overview?grade=六年级"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ API调用成功")
        print(f"\n返回数据:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        if result.get("success") and result.get("data"):
            data = result["data"]
            print(f"\n统计结果:")
            print(f"  已测人数: {data.get('tested')}")
            print(f"  优秀率: {data.get('excellentRate')}%")
            print(f"  良好率: {data.get('goodRate')}%")
            
            if "gradeDistribution" in data:
                print(f"\n等级分布:")
                for grade, count in data["gradeDistribution"].items():
                    print(f"    {grade}: {count}人")
    else:
        print(f"✗ API调用失败")
        print(f"错误: {response.text}")
        
except Exception as e:
    print(f"✗ 请求失败: {e}")

# 测试全校统计
print("\n=== 测试全校统计API ===\n")
url_all = "http://localhost:8000/api/sports/tests/statistics/overview"

try:
    response = requests.get(url_all, headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ API调用成功")
        
        if result.get("success") and result.get("data"):
            data = result["data"]
            print(f"\n全校统计结果:")
            print(f"  已测人数: {data.get('tested')}")
            print(f"  优秀率: {data.get('excellentRate')}%")
            print(f"  良好率: {data.get('goodRate')}%")
            
            if "gradeDistribution" in data:
                print(f"\n等级分布:")
                for grade, count in data["gradeDistribution"].items():
                    print(f"    {grade}: {count}人")
    else:
        print(f"✗ API调用失败")
        print(f"错误: {response.text}")
        
except Exception as e:
    print(f"✗ 请求失败: {e}")
