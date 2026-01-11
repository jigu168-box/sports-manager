#!/usr/bin/env python3
"""
简单API测试脚本
"""

import requests
import json

def test_api():
    base_url = "http://localhost:8001"
    
    print("🧪 测试V2 API端点...")
    
    # 测试统计API
    try:
        print("\n📊 测试统计API...")
        response = requests.get(f"{base_url}/api/v2/academic/students/statistics", timeout=5)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"统计数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"❌ 统计API请求失败: {e}")
    
    # 测试学生列表API
    try:
        print("\n👥 测试学生列表API...")
        response = requests.get(f"{base_url}/api/v2/academic/students/", timeout=5)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"学生列表: 总数={data.get('total', 0)}, 项目数={len(data.get('items', []))}")
            if data.get('items'):
                print(f"第一个学生: {data['items'][0]}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"❌ 学生列表API请求失败: {e}")
    
    # 测试离校学生API
    try:
        print("\n🚪 测试离校学生API...")
        response = requests.get(f"{base_url}/api/v2/academic/students/?status=inactive", timeout=5)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"离校学生: 总数={data.get('total', 0)}, 项目数={len(data.get('items', []))}")
        else:
            print(f"错误响应: {response.text}")
    except Exception as e:
        print(f"❌ 离校学生API请求失败: {e}")

if __name__ == "__main__":
    test_api()