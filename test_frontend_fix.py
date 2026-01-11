#!/usr/bin/env python3
"""
测试前端修复后的效果
"""

import requests
import json

def test_frontend_fix():
    base_url = "http://localhost:8001/api/v2"
    
    print("🧪 测试前端修复后的API效果...")
    
    # 测试默认学生列表（应该显示所有学生）
    try:
        print("\n👥 测试默认学生列表API（无status参数）...")
        response = requests.get(f"{base_url}/academic/students/", timeout=5)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 学生列表: 总数={data.get('total', 0)}, 当前页项目数={len(data.get('items', []))}")
            
            if data.get('items'):
                first_student = data['items'][0]
                print(f"第一个学生: {first_student['real_name']}, 状态: {first_student['status']}")
                
                # 统计状态分布
                status_count = {}
                for student in data['items']:
                    status = student.get('status', 'unknown')
                    status_count[status] = status_count.get(status, 0) + 1
                print(f"当前页状态分布: {status_count}")
        else:
            print(f"❌ 错误响应: {response.text}")
    except Exception as e:
        print(f"❌ 请求失败: {e}")
    
    # 测试统计API
    try:
        print("\n📊 测试统计API...")
        response = requests.get(f"{base_url}/academic/students/statistics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            stats = data.get('data', {})
            print(f"✅ 统计数据:")
            print(f"  - 总学生数: {stats.get('total', 0)}")
            print(f"  - 状态分布: {stats.get('statusStats', {})}")
            print(f"  - 性别分布: {stats.get('genderStats', {})}")
            print(f"  - 未分配班级: {stats.get('unassignedCount', 0)}")
    except Exception as e:
        print(f"❌ 统计API请求失败: {e}")
    
    # 测试只查询active学生
    try:
        print("\n🟢 测试只查询active学生...")
        response = requests.get(f"{base_url}/academic/students/?status=active", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Active学生: 总数={data.get('total', 0)}")
    except Exception as e:
        print(f"❌ Active学生查询失败: {e}")
    
    # 测试只查询inactive学生
    try:
        print("\n🔴 测试只查询inactive学生...")
        response = requests.get(f"{base_url}/academic/students/?status=inactive", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Inactive学生: 总数={data.get('total', 0)}")
    except Exception as e:
        print(f"❌ Inactive学生查询失败: {e}")

if __name__ == "__main__":
    test_frontend_fix()