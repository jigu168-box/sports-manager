#!/usr/bin/env python3
"""
调试学生数据问题
"""

import requests
import json

def debug_student_data():
    """调试学生数据"""
    base_url = "http://localhost:8001"
    
    print("🔧 调试学生数据问题...")
    print("=" * 50)
    
    # 先登录获取token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        # 登录
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code != 200:
            print(f"❌ 登录失败: {login_response.status_code}")
            return
            
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 获取学生列表
        print("\n1️⃣ 获取学生列表...")
        students_response = requests.get(
            f"{base_url}/api/v2/academic/students?page=1&page_size=5", 
            headers=headers
        )
        
        if students_response.status_code == 200:
            data = students_response.json()
            print(f"✅ 成功获取学生数据")
            print(f"📊 总数: {data.get('total', 0)}")
            print(f"📄 当前页学生数: {len(data.get('items', []))}")
            
            # 检查前几个学生的数据结构
            print("\n📋 学生数据样本:")
            for i, student in enumerate(data.get('items', [])[:3]):
                print(f"\n学生 {i+1}:")
                print(f"  ID: {student.get('id')}")
                print(f"  学号: {student.get('student_no')}")
                print(f"  姓名: {student.get('name')} {'❌ 缺失' if not student.get('name') else '✅'}")
                print(f"  性别: {student.get('gender')}")
                print(f"  年级: {student.get('grade')}")
                print(f"  班级: {student.get('class_name')}")
                print(f"  班级ID: {student.get('class_id')}")
                
                # 显示所有字段
                print(f"  所有字段: {list(student.keys())}")
        else:
            print(f"❌ 获取学生列表失败: {students_response.status_code}")
            print(f"📝 错误: {students_response.text}")
            
        # 获取班级列表
        print("\n2️⃣ 获取班级列表...")
        classes_response = requests.get(
            f"{base_url}/api/v2/academic/classes?page=1&page_size=5", 
            headers=headers
        )
        
        if classes_response.status_code == 200:
            data = classes_response.json()
            print(f"✅ 成功获取班级数据")
            print(f"📊 总数: {data.get('total', 0)}")
            
            # 检查班级数据
            print("\n📋 班级数据样本:")
            for i, cls in enumerate(data.get('items', [])[:3]):
                print(f"\n班级 {i+1}:")
                print(f"  ID: {cls.get('id')}")
                print(f"  编码: {cls.get('class_code')}")
                print(f"  名称: {cls.get('class_name')}")
                print(f"  年级: {cls.get('grade')}")
                print(f"  学生数: {cls.get('student_count', 0)}")
        else:
            print(f"❌ 获取班级列表失败: {classes_response.status_code}")
            
    except Exception as e:
        print(f"❌ 调试过程出错: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🏁 学生数据调试完成")

if __name__ == "__main__":
    debug_student_data()