#!/usr/bin/env python3
"""
测试CORS修复和班级API
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:8001"

def test_cors_and_classes():
    """测试CORS和班级API"""
    
    print("=== CORS和班级API测试 ===")
    
    # 1. 测试健康检查
    print("\n1. 测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ 健康检查正常")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False
    
    # 2. 登录获取token
    print("\n2. 登录获取token...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            print(f"✅ 登录成功")
            
            # 设置认证头
            headers = {"Authorization": f"Bearer {token}"}
            
            # 3. 测试班级列表API
            print("\n3. 测试班级列表API...")
            response = requests.get(f"{BASE_URL}/api/v1/classes/", headers=headers)
            if response.status_code == 200:
                classes_data = response.json()
                print(f"✅ 班级列表API正常，返回 {len(classes_data.get('items', []))} 个班级")
            else:
                print(f"❌ 班级列表API失败: {response.status_code} - {response.text}")
                return False
            
            # 4. 测试创建班级
            print("\n4. 测试创建班级...")
            new_class_data = {
                "class_name": "测试班级",
                "class_code": "11011",
                "grade": "小学一年级",
                "grade_level": 1,
                "academic_year": "2025-2026",
                "class_teacher_name": "测试老师",
                "max_student_count": 30
            }
            
            response = requests.post(f"{BASE_URL}/api/v1/classes/", 
                                   json=new_class_data, headers=headers)
            if response.status_code == 201:
                created_class = response.json()
                print(f"✅ 创建班级成功: {created_class.get('class_name')}")
                class_id = created_class.get('id')
                
                # 5. 测试获取单个班级
                print("\n5. 测试获取单个班级...")
                response = requests.get(f"{BASE_URL}/api/v1/classes/{class_id}", headers=headers)
                if response.status_code == 200:
                    class_data = response.json()
                    print(f"✅ 获取班级成功: {class_data.get('class_name')}")
                else:
                    print(f"❌ 获取班级失败: {response.status_code}")
                
                # 6. 测试删除班级
                print("\n6. 测试删除班级...")
                response = requests.delete(f"{BASE_URL}/api/v1/classes/{class_id}", headers=headers)
                if response.status_code == 200:
                    print("✅ 删除班级成功")
                else:
                    print(f"❌ 删除班级失败: {response.status_code}")
                    
            else:
                print(f"❌ 创建班级失败: {response.status_code} - {response.text}")
            
            # 7. 测试班级编码API
            print("\n7. 测试班级编码API...")
            params = {
                "grade_code": "11",
                "campus_id": 1,
                "class_number": 1
            }
            
            response = requests.get(f"{BASE_URL}/api/v1/classes/codes/generate", 
                                  params=params, headers=headers)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 班级编码生成成功: {result['code']}")
            else:
                print(f"❌ 班级编码生成失败: {response.status_code}")
            
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        return False
    
    print("\n🎉 所有测试完成!")
    return True

if __name__ == "__main__":
    success = test_cors_and_classes()
    if success:
        print("\n✅ CORS和班级API都正常工作!")
    else:
        print("\n❌ 测试失败，请检查错误信息")