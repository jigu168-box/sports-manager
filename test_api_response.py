#!/usr/bin/env python3
"""
测试API响应中的年级显示
"""

import requests
import json

def test_classes_api():
    """测试班级API响应"""
    try:
        # 获取访问令牌
        login_url = "http://localhost:8003/api/v1/auth/login"
        login_data = {
            "username": "admin_user",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data)
        if response.status_code != 200:
            print(f"登录失败: {response.status_code}")
            return
        
        token = response.json().get("access_token")
        if not token:
            print("无法获取访问令牌")
            return
        
        # 调用班级API
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        classes_url = "http://localhost:8003/api/v1/classes/"
        response = requests.get(classes_url, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            classes = result.get('items', [])
            
            print(f"API返回 {len(classes)} 个班级:")
            print("ID | 年级 | 班级名称 | 学生人数")
            print("-" * 50)
            
            for cls in classes[:10]:  # 只显示前10个
                class_id = cls.get('id')
                grade = cls.get('grade')
                class_name = cls.get('className')
                student_count = cls.get('currentStudentCount', 0)
                
                print(f"{class_id:2d} | {grade:6s} | {class_name:10s} | {student_count}")
                
                # 检查年级格式
                if grade and (grade.isdigit() or grade in ["11", "12", "13"]):
                    print(f"   ⚠️  年级为编码格式: {grade}")
        else:
            print(f"API调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("无法连接到服务器，请确保后端服务正在运行")
    except Exception as e:
        print(f"测试失败: {str(e)}")

if __name__ == "__main__":
    test_classes_api()