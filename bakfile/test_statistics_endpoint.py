"""
测试体测统计接口
检查 /api/sports/tests/statistics 接口是否存在
"""
import requests
import json

# 后端地址
BASE_URL = "http://localhost:8000"

# 测试接口
def test_statistics_endpoints():
    """测试各个统计接口"""
    
    # 需要先登录获取token
    login_url = f"{BASE_URL}/api/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    print("=" * 60)
    print("1. 登录获取token...")
    print("=" * 60)
    
    try:
        response = requests.post(login_url, json=login_data)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            print(f"✓ 登录成功，获取到token")
            
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            # 测试不同的统计接口
            endpoints = [
                "/api/sports/tests/statistics",
                "/api/sports/tests/statistics/summary",
                "/api/sports/tests/statistics/table",
                "/api/sports/tests/statistics/overview"
            ]
            
            for endpoint in endpoints:
                print("\n" + "=" * 60)
                print(f"测试接口: {endpoint}")
                print("=" * 60)
                
                try:
                    url = f"{BASE_URL}{endpoint}"
                    response = requests.get(url, headers=headers)
                    print(f"状态码: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        print(f"✓ 接口可用")
                        print(f"返回数据结构:")
                        print(json.dumps(data, indent=2, ensure_ascii=False)[:500])
                    elif response.status_code == 404:
                        print(f"✗ 接口不存在 (404)")
                    else:
                        print(f"✗ 请求失败: {response.text[:200]}")
                        
                except Exception as e:
                    print(f"✗ 请求异常: {str(e)}")
        else:
            print(f"✗ 登录失败: {response.text}")
            
    except Exception as e:
        print(f"✗ 登录异常: {str(e)}")

if __name__ == "__main__":
    test_statistics_endpoints()
