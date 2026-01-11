#!/usr/bin/env python3
"""
测试学生API
"""

import requests
import json
from datetime import date

# 测试配置
BASE_URL = "http://localhost:8001"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

def test_student_api():
    """测试学生API"""
    print("🧪 测试学生API")
    print("=" * 60)
    
    # 1. 登录获取token
    print("1. 登录获取token...")
    login_data = {
        "username": TEST_USERNAME,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code} - {response.text}")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功")
    
    # 2. 测试创建学生
    print("\n2. 测试创建学生...")
    student_data = {
        "student_no": f"TEST{int(date.today().strftime('%Y%m%d'))}001",
        "real_name": "测试学生",
        "gender": "male",
        "birth_date": "2010-01-01",
        "id_card": None,
        "health_status": None,
        "allergy_info": None,
        "special_notes": None,
        "enrollment_date": date.today().isoformat()
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/students/", json=student_data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.text}")
    
    if response.status_code == 200:
        print("✅ 学生创建成功")
        student_id = response.json()["id"]
    elif response.status_code == 422:
        print("❌ 数据验证失败")
        error_detail = response.json()
        print(f"错误详情: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
        return
    else:
        print(f"❌ 创建失败: {response.status_code}")
        return
    
    # 3. 测试获取学生列表
    print("\n3. 测试获取学生列表...")
    response = requests.get(f"{BASE_URL}/api/v1/students/", headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 获取成功，共 {data['total']} 个学生")
        if data['items']:
            print(f"第一个学生: {data['items'][0]}")
    else:
        print(f"❌ 获取失败: {response.status_code} - {response.text}")
    
    # 4. 测试无效数据
    print("\n4. 测试无效数据...")
    invalid_data = {
        "student_no": "",  # 空学籍号
        "real_name": "",   # 空姓名
        "gender": "invalid",  # 无效性别
        "birth_date": "invalid-date"  # 无效日期
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/students/", json=invalid_data, headers=headers)
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 422:
        print("✅ 数据验证正常工作")
        error_detail = response.json()
        print(f"验证错误: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
    else:
        print(f"❌ 验证异常: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_student_api()