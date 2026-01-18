"""
测试Dashboard统计API
检查返回的数据结构
"""
import requests
import json

# 登录获取token
login_url = "http://localhost:8000/api/auth/login"
login_data = {
    "username": "admin",
    "password": "admin123"
}

try:
    print("=== 登录获取Token ===\n")
    response = requests.post(login_url, json=login_data)
    response.raise_for_status()
    token_data = response.json()
    access_token = token_data.get("access_token")
    print(f"✓ 登录成功，Token: {access_token[:20]}...\n")
except Exception as e:
    print(f"✗ 登录失败: {e}")
    exit(1)

# 测试统计API
print("=== 测试统计API ===\n")
stats_url = "http://localhost:8000/api/sports/tests/statistics"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(stats_url, headers=headers)
    response.raise_for_status()
    data = response.json()
    
    print("✓ API调用成功\n")
    print("=== 返回数据结构 ===\n")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
    # 检查charts数据
    print("\n=== Charts数据检查 ===\n")
    charts = data.get("charts", {})
    
    print(f"scoreDistribution: {len(charts.get('scoreDistribution', []))} 条数据")
    print(f"gradeComparison: {len(charts.get('gradeComparison', []))} 条数据")
    print(f"genderComparison: {len(charts.get('genderComparison', []))} 条数据")
    print(f"itemAnalysis: {len(charts.get('itemAnalysis', []))} 条数据")
    
    # 详细查看gradeComparison和genderComparison
    print("\n=== gradeComparison详情 ===")
    for item in charts.get('gradeComparison', []):
        print(f"  {item}")
    
    print("\n=== genderComparison详情 ===")
    for item in charts.get('genderComparison', []):
        print(f"  {item}")
        
except Exception as e:
    print(f"✗ API调用失败: {e}")
    if hasattr(e, 'response') and e.response:
        print(f"响应内容: {e.response.text}")
