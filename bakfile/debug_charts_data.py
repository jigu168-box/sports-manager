"""
调试图表数据问题
检查API返回的数据结构和内容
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
    print("=== 登录 ===\n")
    response = requests.post(login_url, json=login_data)
    response.raise_for_status()
    token_data = response.json()
    access_token = token_data.get("access_token")
    print(f"✓ 登录成功\n")
except Exception as e:
    print(f"✗ 登录失败: {e}")
    exit(1)

# 测试统计API
print("=== 获取统计数据 ===\n")
stats_url = "http://localhost:8000/api/sports/tests/statistics"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(stats_url, headers=headers)
    response.raise_for_status()
    data = response.json()
    
    charts = data.get("charts", {})
    
    print("=== gradeComparison (年级成绩趋势) ===")
    grade_data = charts.get('gradeComparison', [])
    print(f"数据条数: {len(grade_data)}")
    print(f"数据类型: {type(grade_data)}")
    print(f"是否为数组: {isinstance(grade_data, list)}")
    
    if grade_data:
        print("\n详细数据:")
        for i, item in enumerate(grade_data):
            print(f"  [{i}] {json.dumps(item, ensure_ascii=False)}")
            print(f"      - grade类型: {type(item.get('grade'))}, 值: {item.get('grade')}")
            print(f"      - score类型: {type(item.get('score'))}, 值: {item.get('score')}")
    else:
        print("⚠️  数据为空!")
    
    print("\n=== genderComparison (性别成绩对比) ===")
    gender_data = charts.get('genderComparison', [])
    print(f"数据条数: {len(gender_data)}")
    print(f"数据类型: {type(gender_data)}")
    print(f"是否为数组: {isinstance(gender_data, list)}")
    
    if gender_data:
        print("\n详细数据:")
        for i, item in enumerate(gender_data):
            print(f"  [{i}] {json.dumps(item, ensure_ascii=False)}")
            print(f"      - gender类型: {type(item.get('gender'))}, 值: {item.get('gender')}")
            print(f"      - score类型: {type(item.get('score'))}, 值: {item.get('score')}")
    else:
        print("⚠️  数据为空!")
    
    print("\n=== itemAnalysis (项目达标率) ===")
    item_data = charts.get('itemAnalysis', [])
    print(f"数据条数: {len(item_data)}")
    
    if item_data:
        print("\n详细数据:")
        for i, item in enumerate(item_data):
            print(f"  [{i}] {json.dumps(item, ensure_ascii=False)}")
    
    print("\n=== scoreDistribution (成绩分布) ===")
    score_data = charts.get('scoreDistribution', [])
    print(f"数据条数: {len(score_data)}")
    
    if score_data:
        print("\n详细数据:")
        for i, item in enumerate(score_data):
            print(f"  [{i}] {json.dumps(item, ensure_ascii=False)}")
    
    # 保存完整数据到文件
    with open('debug_charts_full_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("\n✓ 完整数据已保存到 debug_charts_full_data.json")
    
except Exception as e:
    print(f"✗ API调用失败: {e}")
    if hasattr(e, 'response') and e.response:
        print(f"响应内容: {e.response.text}")
