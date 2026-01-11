#!/usr/bin/env python3
"""
测试班级搜索功能
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_class_search():
    """测试班级搜索功能"""
    session = requests.Session()
    
    print("🔍 测试班级搜索功能")
    print("=" * 50)
    
    try:
        # 1. 管理员登录
        print("1. 管理员登录...")
        login_data = {"username": "admin", "password": "admin123"}
        response = session.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
            
        token = response.json()["access_token"]
        session.headers.update({"Authorization": f"Bearer {token}"})
        print("✅ 登录成功")
        
        # 2. 测试不同的班级搜索条件
        test_cases = [
            {"className": "1班", "description": "搜索班级编号 '1班'"},
            {"className": "主校区1班", "description": "搜索完整班级名称 '主校区1班'"},
            {"className": "一年级1班", "description": "搜索班级表中的班级名称 '一年级1班'"},
            {"grade": "一年级", "description": "搜索年级 '一年级'"},
            {"grade": "一年级", "className": "1班", "description": "搜索年级 '一年级' + 班级 '1班'"},
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{i}. {test_case['description']}")
            
            # 构建查询参数
            params = {k: v for k, v in test_case.items() if k != 'description'}
            
            response = session.get(f"{BASE_URL}/api/v1/students/", params=params)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ 搜索成功，找到 {data.get('total', 0)} 个学生")
                
                # 显示前3个结果
                for j, student in enumerate(data.get('items', [])[:3]):
                    print(f"     学生{j+1}: {student.get('name', '未知')} - 年级: {student.get('grade', '未知')} - 班级: {student.get('className', '未知')}")
                    
                if data.get('total', 0) > 3:
                    print(f"     ... 还有 {data.get('total', 0) - 3} 个学生")
            else:
                print(f"   ❌ 搜索失败: {response.status_code}")
                print(f"     响应内容: {response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    test_class_search()