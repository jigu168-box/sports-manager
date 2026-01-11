#!/usr/bin/env python3
"""
检查V2 API实际返回的数据
"""

import requests
import json

def main():
    # Test V2 login
    login_data = {'username': 'admin', 'password': 'admin123'}
    response = requests.post('http://localhost:8001/api/v2/auth/login', json=login_data)
    
    if response.status_code == 200:
        token = response.json().get('access_token')
        headers = {'Authorization': f'Bearer {token}'}
        
        print('=== V2学生API数据 ===')
        students_response = requests.get('http://localhost:8001/api/v2/academic/students?page_size=5', headers=headers)
        if students_response.status_code == 200:
            students_data = students_response.json()
            print(f'总数: {students_data.get("total", 0)}')
            for student in students_data.get('items', [])[:3]:
                print(f'学生: {student.get("real_name")} - class_id: {student.get("class_id")} - class_name: {student.get("class_name")}')
        else:
            print(f'获取学生失败: {students_response.text}')
        
        print('\n=== V2班级API数据 ===')
        classes_response = requests.get('http://localhost:8001/api/v2/academic/classes?page_size=5', headers=headers)
        if classes_response.status_code == 200:
            classes_data = classes_response.json()
            print(f'总数: {classes_data.get("total", 0)}')
            for cls in classes_data.get('items', [])[:3]:
                print(f'班级: {cls.get("class_name")} (ID: {cls.get("id")}) - 学生数: {cls.get("student_count")}')
        else:
            print(f'获取班级失败: {classes_response.text}')
    else:
        print(f'登录失败: {response.text}')

if __name__ == "__main__":
    main()