#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试V2批量导入功能
"""

import requests
import json

# API配置
BASE_URL = "http://localhost:8000"
API_V2_BASE = f"{BASE_URL}/api/v2"

def get_auth_token():
    """获取认证token"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 登录请求失败: {str(e)}")
        return None

def test_batch_import():
    """测试批量导入功能"""
    
    print("🔐 获取认证token...")
    token = get_auth_token()
    if not token:
        print("❌ 无法获取token，测试终止")
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print("✅ 认证成功")
    
    # 测试数据
    test_import_data = {
        "mode": "incremental",
        "auto_create_classes": True,
        "students": [
            {
                "real_name": "测试学生1",
                "gender": "male",
                "student_no": "G110101200001011234",
                "ethnicity": "汉族",
                "home_address": "北京市朝阳区"
            },
            {
                "real_name": "测试学生2", 
                "gender": "female",
                "student_no": "G110101200002025678",
                "ethnicity": "满族",
                "home_address": "北京市海淀区"
            }
        ]
    }
    
    print("\n📤 测试批量导入...")
    try:
        response = requests.post(
            f"{API_V2_BASE}/academic/students/batch-import", 
            headers=headers,
            json=test_import_data,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 批量导入成功")
            print(f"导入结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print("❌ 批量导入失败")
            
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")
    
    # 验证导入结果
    print("\n📊 验证导入结果...")
    try:
        response = requests.get(f"{API_V2_BASE}/academic/students/", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 当前学生数量: {data.get('total', 0)}")
            if data.get('items'):
                for student in data['items'][:2]:  # 显示前2个学生
                    print(f"  - {student.get('real_name')}: {student.get('student_no')}")
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 验证请求失败: {str(e)}")

def main():
    print("🧪 V2批量导入功能测试")
    print("=" * 50)
    
    test_batch_import()
    
    print("\n" + "=" * 50)
    print("测试完成")

if __name__ == "__main__":
    main()