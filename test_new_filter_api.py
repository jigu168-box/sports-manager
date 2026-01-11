#!/usr/bin/env python3
"""
测试新的过滤API功能
验证grade_code, class_code, grade_codes, class_codes参数
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v2/academic/students"

def test_api_endpoint(params, description):
    """测试API端点"""
    print(f"\n=== {description} ===")
    print(f"参数: {params}")
    
    try:
        response = requests.get(BASE_URL, params=params)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"总数: {data.get('total', 0)}")
            print(f"返回学生数: {len(data.get('items', []))}")
            
            # 显示前3个学生的基本信息
            for i, student in enumerate(data.get('items', [])[:3]):
                print(f"  学生{i+1}: {student.get('real_name')} - {student.get('grade_name')} - {student.get('class_name')}")
        else:
            print(f"错误: {response.text}")
            
    except Exception as e:
        print(f"请求失败: {e}")

def main():
    print("测试新的学生过滤API功能")
    
    # 测试1: 单个年级编号
    test_api_endpoint(
        {"grade_code": "11", "page": 1, "page_size": 5},
        "单个年级编号过滤 (grade_code=11)"
    )
    
    # 测试2: 多个年级编号
    test_api_endpoint(
        {"grade_codes": "11,12", "page": 1, "page_size": 5},
        "多个年级编号过滤 (grade_codes=11,12)"
    )
    
    # 测试3: 单个班级编号
    test_api_endpoint(
        {"class_code": "11001", "page": 1, "page_size": 5},
        "单个班级编号过滤 (class_code=11001)"
    )
    
    # 测试4: 多个班级编号
    test_api_endpoint(
        {"class_codes": "11001,11002", "page": 1, "page_size": 5},
        "多个班级编号过滤 (class_codes=11001,11002)"
    )
    
    # 测试5: 组合过滤
    test_api_endpoint(
        {"grade_codes": "11,12", "gender": "male", "page": 1, "page_size": 5},
        "组合过滤 (年级+性别)"
    )
    
    # 测试6: 向后兼容性测试
    test_api_endpoint(
        {"grade": "11", "page": 1, "page_size": 5},
        "向后兼容性测试 (旧参数grade=11)"
    )

if __name__ == "__main__":
    main()