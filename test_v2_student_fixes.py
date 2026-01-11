#!/usr/bin/env python3
"""
测试V2学生管理修复
验证年级、班级显示、学籍号字段、学生来源提取等功能
"""

import requests
import json
import time

# 配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """登录获取token"""
    response = requests.post(f"{API_BASE}/auth/login", 
                           json={"username": "admin", "password": "admin123"},
                           timeout=10)
    
    if response.status_code == 200:
        token = response.json().get('access_token')
        print(f"✅ 登录成功，Token: {token[:20]}...")
        return token
    else:
        raise Exception(f"登录失败: {response.status_code}")

def test_student_list(token):
    """测试学生列表，检查字段显示"""
    print("\n🧪 测试学生列表字段显示...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_BASE}/academic/students/", headers=headers, timeout=10)
    
    if response.status_code == 200:
        result = response.json()
        students = result.get('items', [])
        
        print(f"   学生总数: {result.get('total', 0)}")
        
        if students:
            student = students[0]
            print(f"   示例学生数据:")
            print(f"     姓名: {student.get('real_name', '未设置')}")
            print(f"     年级: {student.get('grade', '未分配')}")
            print(f"     班级编码: {student.get('class_code', '未分配')}")
            print(f"     学籍号: {student.get('student_no', '未设置')}")
            print(f"     教育ID: {student.get('education_id', '未设置')}")
            print(f"     学生来源: {student.get('origin', '未知')}")
            print(f"     身份证号: {student.get('id_card', '未设置')}")
        
        return result
    else:
        raise Exception(f"获取学生列表失败: {response.status_code}")

def test_create_student_with_class(token):
    """测试创建学生并自动创建班级"""
    print("\n🧪 测试创建学生并自动创建班级...")
    
    headers = {"Authorization": f"Bearer {token}"}
    timestamp = int(time.time())  # 使用完整时间戳
    
    # 创建测试学生数据
    student_data = {
        "real_name": f"测试学生{timestamp}",
        "gender": "male",
        "birth_date": "2010-01-01",
        "student_no": f"G110106201001{timestamp % 100000:05d}",  # 更长的随机数
        "education_id": f"E2024{timestamp % 100000:05d}",
        "ethnicity": "汉族",
        "home_address": "北京市朝阳区",
        "id_card": f"110106201001{timestamp % 100000:05d}",  # 北京身份证号
        "status": "active"
    }
    
    response = requests.post(f"{API_BASE}/academic/students/", 
                           json=student_data, headers=headers, timeout=10)
    
    if response.status_code == 201:
        result = response.json()
        print(f"   创建学生成功，ID: {result.get('id')}")
        return result
    else:
        raise Exception(f"创建学生失败: {response.status_code} - {response.text[:100]}")

def test_batch_import_with_auto_class(token):
    """测试批量导入并自动创建班级"""
    print("\n🧪 测试批量导入并自动创建班级...")
    
    headers = {"Authorization": f"Bearer {token}"}
    timestamp = int(time.time())  # 使用完整时间戳
    
    # 准备批量导入数据
    import_data = {
        "mode": "incremental",
        "auto_create_classes": True,
        "students": [
            {
                "real_name": f"批量学生1_{timestamp}",
                "gender": "male",
                "birth_date": "2010-01-01",
                "grade": "1",
                "class_name": "11012",  # 班级编码
                "student_no": f"G110106201001{timestamp % 100000 + 1:05d}",
                "education_id": f"E2024{timestamp % 100000 + 1:05d}",
                "ethnicity": "汉族",
                "home_address": "北京市东城区",
                "id_card": f"110106201001{timestamp % 100000 + 1:05d}"
            },
            {
                "real_name": f"批量学生2_{timestamp}",
                "gender": "female", 
                "birth_date": "2010-02-01",
                "grade": "1",
                "class_name": "11012",  # 同一个班级
                "student_no": f"G110106201002{timestamp % 100000 + 2:05d}",
                "education_id": f"E2024{timestamp % 100000 + 2:05d}",
                "ethnicity": "汉族",
                "home_address": "北京市西城区",
                "id_card": f"110106201002{timestamp % 100000 + 2:05d}"
            }
        ]
    }
    
    response = requests.post(f"{API_BASE}/academic/students/batch-import", 
                           json=import_data, headers=headers, timeout=15)
    
    if response.status_code == 200:
        result = response.json()
        print(f"   批量导入结果:")
        print(f"     总数: {result.get('total', 0)}")
        print(f"     成功: {result.get('success', 0)}")
        print(f"     创建: {result.get('created', 0)}")
        print(f"     失败: {result.get('failed', 0)}")
        if result.get('errors'):
            print(f"     错误: {result['errors'][:2]}")  # 只显示前2个错误
        return result
    else:
        raise Exception(f"批量导入失败: {response.status_code} - {response.text[:100]}")

def test_class_list_after_import(token):
    """测试导入后班级列表"""
    print("\n🧪 测试导入后班级列表...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_BASE}/academic/classes/", headers=headers, timeout=10)
    
    if response.status_code == 200:
        result = response.json()
        classes = result.get('items', [])
        
        print(f"   班级总数: {result.get('total', 0)}")
        
        if classes:
            for cls in classes[-3:]:  # 显示最后3个班级
                print(f"     班级: {cls.get('class_code')} - {cls.get('class_name')}")
                print(f"       年级: {cls.get('grade')}, 学生数: {cls.get('student_count', 0)}")
        
        return result
    else:
        raise Exception(f"获取班级列表失败: {response.status_code}")

def main():
    """主测试函数"""
    print("=" * 60)
    print("🧪 V2学生管理修复验证测试")
    print("=" * 60)
    
    try:
        # 1. 登录
        token = test_login()
        
        # 2. 测试学生列表字段显示
        test_student_list(token)
        
        # 3. 测试创建学生
        test_create_student_with_class(token)
        
        # 4. 测试批量导入并自动创建班级
        test_batch_import_with_auto_class(token)
        
        # 5. 测试导入后班级列表
        test_class_list_after_import(token)
        
        print("\n" + "=" * 60)
        print("🎉 V2学生管理修复验证完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")

if __name__ == "__main__":
    main()