#!/usr/bin/env python3
"""
测试永久删除API
"""

import requests
import json

def test_permanent_delete():
    base_url = "http://localhost:8001/api/v2"
    
    print("🗑️ 测试永久删除API...")
    
    # 首先检查当前学生数量
    try:
        print("\n📊 检查删除前的学生数量...")
        response = requests.get(f"{base_url}/academic/students/statistics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            total = data.get('data', {}).get('total', 0)
            print(f"删除前学生总数: {total}")
        else:
            print(f"❌ 获取统计失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 统计请求失败: {e}")
    
    # 测试永久删除API（需要认证）
    try:
        print("\n🗑️ 测试永久删除API...")
        
        # 注意：这个API需要管理员权限和认证token
        # 我们先测试不带token的情况，看看错误信息
        response = requests.delete(f"{base_url}/academic/students/all/permanent", timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 401:
            print("⚠️ 需要认证token，这是正常的")
        elif response.status_code == 403:
            print("⚠️ 需要管理员权限，这是正常的")
        elif response.status_code == 200:
            print("✅ 永久删除成功")
        else:
            print(f"❌ 意外的状态码: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 永久删除请求失败: {e}")

if __name__ == "__main__":
    test_permanent_delete()