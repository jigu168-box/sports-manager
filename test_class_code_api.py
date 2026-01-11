#!/usr/bin/env python3
"""
测试班级编码API
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:8001"

def test_class_code_api():
    """测试班级编码API"""
    
    print("=== 班级编码API测试 ===")
    
    # 1. 登录获取token
    print("\n1. 登录获取token...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            print(f"✅ 登录成功，获取到token")
            
            # 设置认证头
            headers = {"Authorization": f"Bearer {token}"}
            
            # 2. 测试生成班级编码
            print("\n2. 测试生成班级编码...")
            params = {
                "grade_code": "11",
                "campus_id": 1,
                "class_number": 1
            }
            
            response = requests.get(f"{BASE_URL}/api/v1/classes/codes/generate", 
                                  params=params, headers=headers)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 生成编码成功: {result['code']}")
                print(f"   班级信息: {result['info']['full_name']}")
                
                # 3. 测试解析班级编码
                print("\n3. 测试解析班级编码...")
                code = result['code']
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/parse/{code}", 
                                      headers=headers)
                if response.status_code == 200:
                    parse_result = response.json()
                    print(f"✅ 解析编码成功: {parse_result['full_name']}")
                else:
                    print(f"❌ 解析编码失败: {response.text}")
                
                # 4. 测试验证班级编码
                print("\n4. 测试验证班级编码...")
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/validate/{code}", 
                                      headers=headers)
                if response.status_code == 200:
                    validate_result = response.json()
                    print(f"✅ 验证编码成功: {validate_result['is_valid']}")
                    if validate_result['is_valid']:
                        print(f"   班级信息: {validate_result['info']['full_name']}")
                else:
                    print(f"❌ 验证编码失败: {response.text}")
                
                # 5. 测试搜索班级编码
                print("\n5. 测试搜索班级编码...")
                params = {"keyword": "一年级", "limit": 5}
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/search", 
                                      params=params, headers=headers)
                if response.status_code == 200:
                    search_result = response.json()
                    print(f"✅ 搜索编码成功，找到 {search_result['total_found']} 个结果")
                    for item in search_result['results'][:3]:
                        print(f"   {item['code']}: {item['full_name']}")
                else:
                    print(f"❌ 搜索编码失败: {response.text}")
                
                # 6. 测试获取统计信息
                print("\n6. 测试获取统计信息...")
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/statistics", 
                                      headers=headers)
                if response.status_code == 200:
                    stats = response.json()
                    print(f"✅ 获取统计成功")
                    print(f"   总可用编码: {stats['total_possible_codes']}")
                    print(f"   主校区编码: {stats['by_campus']['1']['count']}")
                    print(f"   分校区编码: {stats['by_campus']['2']['count']}")
                else:
                    print(f"❌ 获取统计失败: {response.text}")
                
            else:
                print(f"❌ 生成编码失败: {response.text}")
            
        else:
            print(f"❌ 登录失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
    
    print("\n🎉 班级编码API测试完成!")

if __name__ == "__main__":
    test_class_code_api()