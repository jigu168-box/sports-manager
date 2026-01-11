#!/usr/bin/env python3
"""
测试新管理员API
"""

import requests
import json

def test_new_admin_api():
    """测试新管理员API"""
    print("=== 测试新管理员API ===")
    
    try:
        # 1. 使用新创建的管理员登录
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data, timeout=5)
        print(f"登录状态: {response.status_code}")
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("✅ 登录成功")
            
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            # 2. 测试学生列表API
            print("\n=== 测试学生列表API ===")
            students_url = "http://localhost:8001/api/v1/students/"
            
            response = requests.get(students_url, headers=headers, timeout=10)
            print(f"学生API状态: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                students = result.get('items', [])
                total = result.get('total', 0)
                
                print(f"✅ 获取学生列表成功")
                print(f"📊 总共 {total} 个学生")
                
                if students:
                    print("\n前3个学生信息:")
                    for i, student in enumerate(students[:3]):
                        print(f"{i+1}. 姓名: {student.get('name', 'N/A')}")
                        print(f"   年级: {student.get('grade', 'N/A')}")
                        print(f"   班级: {student.get('className', 'N/A')}")
                        print(f"   学号: {student.get('educationId', 'N/A')}")
                        print("   ---")
                
            else:
                print(f"❌ 学生API失败: {response.status_code}")
                print(f"错误信息: {response.text}")
            
            # 3. 测试批量导入API
            print("\n=== 测试批量导入API ===")
            import_url = "http://localhost:8001/api/v1/students/batch-import"
            import_data = {
                "students": [
                    {
                        "name": "测试学生",
                        "gender": "男",
                        "grade": "一年级",
                        "className": "一年级1班",
                        "educationId": "G110106202601010001"
                    }
                ],
                "mode": "create",
                "auto_create_classes": True
            }
            
            response = requests.post(import_url, headers=headers, json=import_data, timeout=10)
            print(f"批量导入状态: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 批量导入响应: {result}")
            else:
                print(f"❌ 批量导入失败: {response.status_code}")
                print(f"错误信息: {response.text}")
            
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"错误信息: {response.text}")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_admin_api()