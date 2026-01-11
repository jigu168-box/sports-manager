#!/usr/bin/env python3
"""
测试正确的班级编码格式 AABCD
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:8001"

def test_correct_format():
    """测试正确的AABCD格式"""
    
    print("=== 正确班级编码格式测试 (AABCD) ===")
    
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
            
            # 2. 测试AABCD格式编码生成
            print("\n2. 测试AABCD格式编码生成...")
            print("格式说明: AA=年级编码, B=分隔符0, C=校区, D=班级")
            
            test_cases = [
                # AA=11(小学一年级), B=0, C=1(主校区), D=1(1班) -> 11011
                {"grade_code": "11", "campus_id": 1, "class_number": 1, "expected_code": "11011", "expected_name": "小学一年级主校区1班"},
                
                # AA=16(小学六年级), B=0, C=2(分校区), D=3(3班) -> 16023
                {"grade_code": "16", "campus_id": 2, "class_number": 3, "expected_code": "16023", "expected_name": "小学六年级分校区3班"},
                
                # AA=21(初中一年级), B=0, C=1(主校区), D=2(2班) -> 21012
                {"grade_code": "21", "campus_id": 1, "class_number": 2, "expected_code": "21012", "expected_name": "初中一年级主校区2班"},
                
                # AA=33(高中三年级), B=0, C=2(分校区), D=5(5班) -> 33025
                {"grade_code": "33", "campus_id": 2, "class_number": 5, "expected_code": "33025", "expected_name": "高中三年级分校区5班"},
                
                # AA=41(大学一年级), B=0, C=1(主校区), D=4(4班) -> 41014
                {"grade_code": "41", "campus_id": 1, "class_number": 4, "expected_code": "41014", "expected_name": "大学一年级主校区4班"},
            ]
            
            for i, case in enumerate(test_cases, 1):
                params = {
                    "grade_code": case["grade_code"],
                    "campus_id": case["campus_id"],
                    "class_number": case["class_number"]
                }
                
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/generate", 
                                      params=params, headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    code = result['code']
                    full_name = result['info']['full_name']
                    
                    # 验证编码格式
                    if code == case["expected_code"]:
                        print(f"  ✅ 测试{i}: {case['grade_code']}0{case['campus_id']}{case['class_number']} -> {code}")
                        print(f"      解析: {full_name}")
                        
                        # 验证编码结构
                        aa = code[0:2]  # 年级编码
                        b = code[2]     # 分隔符
                        c = code[3]     # 校区
                        d = code[4]     # 班级
                        
                        print(f"      结构: AA={aa}, B={b}, C={c}, D={d}")
                        
                        if b == '0':
                            print(f"      ✅ 分隔符正确 (B=0)")
                        else:
                            print(f"      ❌ 分隔符错误 (B={b}, 应该是0)")
                            
                    else:
                        print(f"  ❌ 测试{i}: 期望 {case['expected_code']}, 实际 {code}")
                else:
                    print(f"  ❌ 测试{i}: 生成失败 - {response.text}")
                print()
            
            # 3. 测试编码解析验证
            print("3. 测试编码解析验证...")
            
            parse_cases = [
                {"code": "11011", "expected": "小学一年级主校区1班"},
                {"code": "16023", "expected": "小学六年级分校区3班"},
                {"code": "21012", "expected": "初中一年级主校区2班"},
                {"code": "33025", "expected": "高中三年级分校区5班"},
                {"code": "41014", "expected": "大学一年级主校区4班"},
            ]
            
            for case in parse_cases:
                response = requests.get(f"{BASE_URL}/api/v1/classes/codes/parse/{case['code']}", 
                                      headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    full_name = result['full_name']
                    
                    # 分析编码结构
                    aa = case['code'][0:2]
                    b = case['code'][2]
                    c = case['code'][3]
                    d = case['code'][4]
                    
                    print(f"  ✅ {case['code']} -> {full_name}")
                    print(f"      结构分析: AA={aa}(年级), B={b}(分隔符), C={c}(校区), D={d}(班级)")
                else:
                    print(f"  ❌ {case['code']}: 解析失败 - {response.text}")
                print()
            
        else:
            print(f"❌ 登录失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
    
    print("🎉 AABCD格式测试完成!")

if __name__ == "__main__":
    test_correct_format()