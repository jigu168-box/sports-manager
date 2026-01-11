#!/usr/bin/env python3
"""
简单测试批量导入API
"""

import requests
import json

def test_simple_batch_import():
    """测试简单的批量导入"""
    
    # API基础URL
    base_url = "http://localhost:8002"
    
    try:
        # 1. 登录获取token
        print("=== 登录 ===")
        login_data = {"username": "admin", "password": "admin123"}
        login_response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        
        if login_response.status_code != 200:
            print(f"登录失败: {login_response.status_code}")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("登录成功")
        
        # 2. 测试不启用班级自动创建的批量导入
        print("\n=== 测试批量导入（不启用班级自动创建） ===")
        test_data = {
            "students": [
                {
                    "姓名": "测试学生1",
                    "性别": "男",
                    "学籍号": "G110106202001010099"
                }
            ],
            "mode": "incremental",
            "auto_create_classes": False
        }
        
        response = requests.post(
            f"{base_url}/api/v1/students/batch-import",
            json=test_data,
            headers=headers
        )
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            print("✅ 批量导入（不启用班级自动创建）成功")
        else:
            print("❌ 批量导入失败")
            return False
        
        # 3. 测试启用班级自动创建的批量导入
        print("\n=== 测试批量导入（启用班级自动创建） ===")
        test_data_with_classes = {
            "students": [
                {
                    "姓名": "测试学生2",
                    "性别": "女",
                    "年级": "三年级",
                    "班级": "测试班级",
                    "学籍号": "G110106202001010098"
                }
            ],
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        response2 = requests.post(
            f"{base_url}/api/v1/students/batch-import",
            json=test_data_with_classes,
            headers=headers
        )
        
        print(f"响应状态码: {response2.status_code}")
        print(f"响应内容: {response2.text}")
        
        if response2.status_code == 200:
            print("✅ 批量导入（启用班级自动创建）成功")
            return True
        else:
            print("❌ 批量导入（启用班级自动创建）失败")
            return False
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始简单批量导入测试...")
    success = test_simple_batch_import()
    
    if success:
        print("\n🎉 测试通过！")
    else:
        print("\n❌ 测试失败！")