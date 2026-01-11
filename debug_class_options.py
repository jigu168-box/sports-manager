#!/usr/bin/env python3
"""
调试班级选项数据
检查学生数据中的班级名称和班级表中的数据
"""

import requests
import json
import re

BASE_URL = "http://localhost:8001"

def debug_class_options():
    """调试班级选项"""
    session = requests.Session()
    
    print("🔍 调试班级选项数据")
    print("=" * 50)
    
    try:
        # 1. 管理员登录
        print("1. 管理员登录...")
        login_data = {"username": "admin", "password": "admin123"}
        response = session.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"   响应内容: {response.text}")
            return False
            
        token = response.json()["access_token"]
        session.headers.update({"Authorization": f"Bearer {token}"})
        print("✅ 登录成功")
    except Exception as e:
        print(f"❌ 登录过程中发生错误: {e}")
        return False
    
    try:
        # 2. 获取学生数据
        print("\n2. 获取学生数据...")
        response = session.get(f"{BASE_URL}/api/v1/students/")
        if response.status_code == 200:
            students_data = response.json()
            print(f"   学生总数: {students_data.get('total', 0)}")
            
            # 提取班级名称
            class_names_from_students = set()
            for student in students_data.get('items', []):
                class_name = student.get('className')
                if class_name:
                    class_names_from_students.add(class_name)
            
            print(f"   从学生数据中提取的班级: {sorted(class_names_from_students)}")
            
            # 显示前几个学生的班级信息
            print("\n   前5个学生的班级信息:")
            for i, student in enumerate(students_data.get('items', [])[:5]):
                print(f"     学生{i+1}: {student.get('name', '未知')} - 年级: {student.get('grade', '未知')} - 班级: {student.get('className', '未知')}")
        else:
            print(f"❌ 获取学生数据失败: {response.status_code}")
            print(f"   响应内容: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 获取学生数据时发生错误: {e}")
        return False
    
    try:
        # 3. 获取班级数据
        print("\n3. 获取班级数据...")
        response = session.get(f"{BASE_URL}/api/v1/classes/")
        if response.status_code == 200:
            classes_data = response.json()
            print(f"   班级总数: {len(classes_data.get('items', []))}")
            
            # 提取班级名称
            class_names_from_classes = set()
            for cls in classes_data.get('items', []):
                class_name = cls.get('className') or cls.get('class_name') or cls.get('name')
                if class_name:
                    class_names_from_classes.add(class_name)
            
            print(f"   从班级数据中提取的班级: {sorted(class_names_from_classes)}")
            
            # 显示班级详细信息
            print("\n   班级详细信息:")
            for i, cls in enumerate(classes_data.get('items', [])):
                print(f"     班级{i+1}: {json.dumps(cls, ensure_ascii=False)}")
        else:
            print(f"❌ 获取班级数据失败: {response.status_code}")
            print(f"   响应内容: {response.text}")
    except Exception as e:
        print(f"❌ 获取班级数据时发生错误: {e}")
    
    try:
        # 4. 合并班级选项
        print("\n4. 合并班级选项...")
        all_class_names = class_names_from_students.union(class_names_from_classes)
        print(f"   所有班级名称: {sorted(all_class_names)}")
        
        # 5. 分析班级名称格式
        print("\n5. 分析班级名称格式...")
        for class_name in sorted(all_class_names):
            print(f"   '{class_name}' - 长度: {len(class_name)}")
        
        # 6. 测试班级编号提取
        print("\n6. 测试班级编号提取...")
        def extract_class_number(class_name):
            if not class_name:
                return None
            
            patterns = [
                r'(\d+班)$',           # 匹配"1班"、"2班"等
                r'主校区(\d+班)$',      # 匹配"主校区1班"等
                r'[一二三四五六七八九]年级(\d+班)$', # 匹配"一年级1班"等
            ]
            
            for pattern in patterns:
                match = re.search(pattern, class_name)
                if match:
                    return match.group(1)
            
            return None
        
        for class_name in sorted(all_class_names):
            class_number = extract_class_number(class_name)
            print(f"   '{class_name}' -> '{class_number}'")
            
    except Exception as e:
        print(f"❌ 分析过程中发生错误: {e}")
    
    return True

if __name__ == "__main__":
    debug_class_options()