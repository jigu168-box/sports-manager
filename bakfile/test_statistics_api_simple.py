#!/usr/bin/env python3
"""
简单测试统计API
"""
import requests
import json

def test_statistics_api():
    # 登录获取token
    login_url = "http://localhost:8000/api/auth/login"
    login_data = {"username": "admin", "password": "admin123"}
    
    print("=== 登录 ===")
    try:
        response = requests.post(login_url, json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            print("✓ 登录成功")
        else:
            print(f"✗ 登录失败: {response.status_code}")
            return
    except Exception as e:
        print(f"✗ 登录异常: {e}")
        return

    # 测试统计API
    print("\n=== 测试统计API ===")
    stats_url = "http://localhost:8000/api/sports/tests/statistics/overview"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(stats_url, headers=headers)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✓ API调用成功")
            print(f"返回数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
            
            # 验证数据结构
            if data.get('success') and data.get('data'):
                stats_data = data['data']
                print(f"\n已测人数: {stats_data.get('tested', 0)}")
                print(f"优秀率: {stats_data.get('excellentRate', 0)}%")
                print(f"良好率: {stats_data.get('goodRate', 0)}%")
                
                grade_dist = stats_data.get('gradeDistribution', {})
                print(f"等级分布: {grade_dist}")
            else:
                print("✗ 数据格式异常")
        else:
            print(f"✗ API调用失败: {response.text}")
            
    except Exception as e:
        print(f"✗ API调用异常: {e}")

if __name__ == '__main__':
    test_statistics_api()