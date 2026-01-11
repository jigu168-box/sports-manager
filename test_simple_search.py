#!/usr/bin/env python3
"""
测试简单的学生搜索
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_simple_search():
    """测试简单搜索"""
    session = requests.Session()
    
    print("🔍 测试简单学生搜索")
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
        
        # 2. 获取所有学生（无搜索条件）
        print("\n2. 获取所有学生...")
        response = session.get(f"{BASE_URL}/api/v1/students/")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ 获取成功，共 {data.get('total', 0)} 个学生")
            
            # 显示前5个学生的详细信息
            for i, student in enumerate(data.get('items', [])[:5]):
                print(f"     学生{i+1}: {student.get('name', '未知')} - 年级: {student.get('grade', '未知')} - 班级: {student.get('className', '未知')}")
        else:
            print(f"   ❌ 获取失败: {response.status_code}")
            print(f"     响应内容: {response.text}")
            return False
        
        # 3. 测试按姓名搜索
        print("\n3. 测试按姓名搜索...")
        if data.get('items'):
            first_student_name = data['items'][0].get('name', '')
            if first_student_name:
                response = session.get(f"{BASE_URL}/api/v1/students/", params={"name": first_student_name})
                
                if response.status_code == 200:
                    search_data = response.json()
                    print(f"   ✅ 按姓名搜索成功，找到 {search_data.get('total', 0)} 个学生")
                else:
                    print(f"   ❌ 按姓名搜索失败: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    test_simple_search()