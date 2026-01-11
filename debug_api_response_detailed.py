#!/usr/bin/env python3
"""
详细调试API响应
"""

import sys
import os
import pandas as pd
import requests
import json

def debug_api_response():
    """调试API响应"""
    print("=" * 60)
    print("详细调试API响应")
    print("=" * 60)
    
    # 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
        
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 获取学生列表
        print("1. 获取学生列表API响应")
        print("-" * 40)
        
        response = requests.get(
            f"{base_url}/api/v2/academic/students/",
            headers=headers,
            params={"page": 1, "page_size": 20}
        )
        
        if response.status_code != 200:
            print(f"❌ 获取学生列表失败: {response.status_code}")
            return False
        
        result = response.json()
        students = result.get('items', [])
        
        print(f"API响应结构:")
        print(f"  - total: {result.get('total', 'Unknown')}")
        print(f"  - page: {result.get('page', 'Unknown')}")
        print(f"  - items count: {len(students)}")
        
        print(f"\n学生详细信息:")
        for i, student in enumerate(students):
            print(f"\n学生 {i+1}:")
            print(f"  完整响应: {json.dumps(student, indent=2, ensure_ascii=False, default=str)}")
            
            # 检查所有可能的班级相关字段
            class_fields = [
                'class_name', 'class_id', 'class_code', 
                'grade', 'grade_code', 'grade_name',
                'academic_year', 'className', 'gradeName'
            ]
            
            print(f"\n  班级相关字段:")
            for field in class_fields:
                value = student.get(field)
                print(f"    - {field}: {value}")
        
        # 获取班级列表
        print(f"\n2. 获取班级列表API响应")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/v2/academic/classes/", headers=headers)
        
        if response.status_code == 200:
            classes_result = response.json()
            classes = classes_result.get('items', [])
            
            print(f"班级API响应结构:")
            print(f"  - total: {classes_result.get('total', 'Unknown')}")
            print(f"  - items count: {len(classes)}")
            
            print(f"\n班级详细信息:")
            for i, cls in enumerate(classes):
                print(f"\n班级 {i+1}:")
                print(f"  完整响应: {json.dumps(cls, indent=2, ensure_ascii=False, default=str)}")
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
        
        # 获取统计信息
        print(f"\n3. 获取统计信息API响应")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/v2/academic/students/statistics", headers=headers)
        
        if response.status_code == 200:
            stats_result = response.json()
            
            print(f"统计API响应:")
            print(f"  完整响应: {json.dumps(stats_result, indent=2, ensure_ascii=False, default=str)}")
        else:
            print(f"❌ 获取统计信息失败: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_api_response()