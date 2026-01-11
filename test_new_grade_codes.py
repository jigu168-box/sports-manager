#!/usr/bin/env python3
"""
测试新的年级编码规则
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:8001"

def test_new_grade_codes():
    """测试新的年级编码规则"""
    
    print("=== 新年级编码规则测试 ===")
    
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
            print(f"✅ 登录成功")
            
            # 设置认证头
            headers = {"Authorization": f"Bearer {token}"}
            
            # 2. 测试各个学段的编码生成
            print("\n2. 测试各学段编码生成...")
            
            test_cases = [
                # 小学
                {"campus_id": 1, "grade_code": "11", "class_number": 1, "expected": "小学一年级主校区1班"},
                {"campus_id": 1, "grade_code": "16", "class_number": 2, "expected": "小学六年级主校区2班"},
                
                # 初中
                {"campus_id": 2, "grade_code": "21", "class_number": 1, "expected": "初中一年级分校区1班"},
                {"campus_id": 1, "grade_code": "23", "class_number": 3, "expected": "初中三年级主校区3班"},
                
                # 高中
                {"campus_id": 1, "grade_code": "31", "class_number": 1, "expected": "高中一年级主校区1班"},
                {"campus_id": 2, "grade_code": "33", "class_number": 2, "expected": "高中三年级分校区2班"},
                
                # 大学
                {"campus_id": 1, "grade_code": "41", "class_number": 1, "expected": "大学一年级主校区1班"},
                {"campus_id": 2, "grade_code": "44", "class_number": 4, "expected": "大学四年级分校区4班"},
            ]
            
            for i, case in enumerate(test_cases, 1):
                params = {
                    "campus_id": case["campus_id"],
                    "grade_code": case["grade_code"],
                    "class_number": case["class_number"]
                }
                
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/generate", 
                                      params=params, headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    code = result['code']
                    full_name = result['info']['full_name']
                    
                    if full_name == case["expected"]:
                        print(f"  ✅ 测试{i}: {code} -> {full_name}")
                    else:
                        print(f"  ❌ 测试{i}: {code} -> {full_name} (期望: {case['expected']})")
                else:
                    print(f"  ❌ 测试{i}: 生成失败 - {response.text}")
            
            # 3. 测试编码解析
            print("\n3. 测试编码解析...")
            
            parse_cases = [
                {"code": "1111", "expected": "小学一年级主校区1班"},
                {"code": "2162", "expected": "小学六年级分校区2班"},
                {"code": "1213", "expected": "初中一年级主校区3班"},
                {"code": "2234", "expected": "初中三年级分校区4班"},
                {"code": "1315", "expected": "高中一年级主校区5班"},
                {"code": "2336", "expected": "高中三年级分校区6班"},
                {"code": "1417", "expected": "大学一年级主校区7班"},
                {"code": "2448", "expected": "大学四年级分校区8班"},
            ]
            
            for case in parse_cases:
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/parse/{case['code']}", 
                                      headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    full_name = result['full_name']
                    
                    if full_name == case["expected"]:
                        print(f"  ✅ {case['code']} -> {full_name}")
                    else:
                        print(f"  ❌ {case['code']} -> {full_name} (期望: {case['expected']})")
                else:
                    print(f"  ❌ {case['code']}: 解析失败 - {response.text}")
            
            # 4. 测试搜索功能
            print("\n4. 测试搜索功能...")
            
            search_cases = ["小学", "初中", "高中", "大学", "一年级", "主校区"]
            
            for keyword in search_cases:
                params = {"keyword": keyword, "limit": 3}
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/search", 
                                      params=params, headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    print(f"  ✅ 搜索'{keyword}': 找到{result['total_found']}个结果")
                    for item in result['results']:
                        print(f"     {item['code']}: {item['full_name']}")
                else:
                    print(f"  ❌ 搜索'{keyword}'失败: {response.text}")
                print()
            
        else:
            print(f"❌ 登录失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
    
    print("🎉 新年级编码规则测试完成!")

if __name__ == "__main__":
    test_new_grade_codes()