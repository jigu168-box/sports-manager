#!/usr/bin/env python3
"""
测试班级API调试
"""

import requests
import json

def test_class_api():
    """测试班级API"""
    
    base_url = "http://localhost:8002"
    
    try:
        # 1. 登录
        print("=== 1. 登录测试 ===")
        login_data = {"username": "admin", "password": "admin123"}
        login_response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        
        if login_response.status_code != 200:
            print(f"登录失败: {login_response.status_code} - {login_response.text}")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")
        
        # 2. 获取班级列表
        print("\n=== 2. 获取班级列表 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code} - {classes_response.text}")
            return False
        
        classes_data = classes_response.json()
        print(f"✅ 班级数量: {len(classes_data.get('items', []))}")
        
        if classes_data.get('items'):
            first_class = classes_data['items'][0]
            print(f"第一个班级: {first_class.get('className', 'N/A')}")
            print(f"学生人数: {first_class.get('currentStudentCount', 0)}/{first_class.get('maxStudentCount', 60)}")
            
            # 3. 测试获取班级学生详情
            print("\n=== 3. 获取班级学生详情 ===")
            class_id = first_class['id']
            detail_response = requests.get(f"{base_url}/api/v1/classes/{class_id}/student-count", headers=headers)
            
            if detail_response.status_code == 200:
                detail_data = detail_response.json()
                print(f"✅ 班级学生详情获取成功")
                print(f"班级名称: {detail_data.get('class_name', 'N/A')}")
                print(f"学生列表长度: {len(detail_data.get('students', []))}")
                print(f"实际学生数: {detail_data.get('actual_student_count', 0)}")
                print(f"数据准确性: {detail_data.get('is_count_accurate', False)}")
                
                # 显示前3个学生
                students = detail_data.get('students', [])
                for i, student in enumerate(students[:3]):
                    print(f"  学生 {i+1}: {student.get('name', 'N/A')} ({student.get('gender', 'N/A')})")
            else:
                print(f"❌ 获取班级学生详情失败: {detail_response.status_code}")
                print(f"错误信息: {detail_response.text}")
                
                # 尝试调试错误
                try:
                    error_data = detail_response.json()
                    print(f"详细错误: {error_data}")
                except:
                    pass
        else:
            print("⚠️ 没有班级数据")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试班级API...")
    success = test_class_api()
    
    if success:
        print("\n🎉 班级API测试完成")
    else:
        print("\n❌ 班级API测试失败")