#!/usr/bin/env python3
"""
测试学生API端点
"""

import requests
import json

def test_students_api():
    """测试学生API"""
    print("=== 测试学生API端点 ===")
    
    try:
        # 1. 登录获取token
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_data = {
            "username": "admin_user",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            return
        
        token = response.json().get("access_token")
        print("✅ 登录成功")
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        # 2. 测试学生列表API
        print("\n=== 测试学生列表API ===")
        students_url = "http://localhost:8001/api/v1/students/"
        
        try:
            response = requests.get(students_url, headers=headers, timeout=10)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                students = result.get('items', [])
                total = result.get('total', 0)
                
                print(f"✅ 获取学生列表成功")
                print(f"📊 总共 {total} 个学生")
                
                if students:
                    print("\n前5个学生信息:")
                    for i, student in enumerate(students[:5]):
                        print(f"{i+1}. {student.get('name', 'N/A')} - {student.get('grade', 'N/A')} - {student.get('className', 'N/A')}")
                else:
                    print("📝 暂无学生数据")
                    
            else:
                print(f"❌ 获取学生列表失败: {response.status_code}")
                print(f"响应内容: {response.text}")
                
        except requests.exceptions.Timeout:
            print("❌ 请求超时")
        except Exception as e:
            print(f"❌ 请求异常: {str(e)}")
        
        # 3. 测试批量导入API
        print("\n=== 测试批量导入API ===")
        import_url = "http://localhost:8001/api/v1/students/batch-import"
        import_data = {
            "students": [],
            "mode": "create",
            "auto_create_classes": True
        }
        
        try:
            response = requests.post(import_url, headers=headers, json=import_data, timeout=10)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 批量导入API响应: {result}")
            else:
                print(f"❌ 批量导入API失败: {response.status_code}")
                print(f"响应内容: {response.text}")
                
        except Exception as e:
            print(f"❌ 批量导入API异常: {str(e)}")
        
        # 4. 检查CORS设置
        print("\n=== 检查CORS设置 ===")
        try:
            # 发送OPTIONS请求检查CORS
            options_response = requests.options(students_url, headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "authorization,content-type"
            })
            
            print(f"OPTIONS请求状态码: {options_response.status_code}")
            print("CORS响应头:")
            for header, value in options_response.headers.items():
                if 'access-control' in header.lower():
                    print(f"  {header}: {value}")
                    
        except Exception as e:
            print(f"❌ CORS检查失败: {str(e)}")
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器，请确保后端正在运行")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_students_api()