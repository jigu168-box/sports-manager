#!/usr/bin/env python3
"""
测试前端班级选项功能
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_frontend_class_options():
    """测试前端班级选项相关的API"""
    session = requests.Session()
    
    print("🔍 测试前端班级选项功能")
    print("=" * 50)
    
    try:
        # 1. 管理员登录
        print("1. 管理员登录...")
        login_data = {"username": "admin", "password": "admin123"}
        response = session.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
            
        token = response.json()["access_token"]
        session.headers.update({"Authorization": f"Bearer {token}"})
        print("✅ 登录成功")
        
        # 2. 获取班级数据（前端需要这个来生成班级选项）
        print("\n2. 获取班级数据...")
        response = session.get(f"{BASE_URL}/api/v1/classes/")
        if response.status_code == 200:
            classes_data = response.json()
            print(f"   ✅ 获取成功，共 {len(classes_data.get('items', []))} 个班级")
            
            for i, cls in enumerate(classes_data.get('items', [])):
                print(f"     班级{i+1}: {cls.get('grade', '未知')} - {cls.get('className', '未知')}")
        else:
            print(f"   ❌ 获取班级数据失败: {response.status_code}")
        
        # 3. 获取学生数据（前端需要这个来生成班级选项）
        print("\n3. 获取学生数据样本...")
        response = session.get(f"{BASE_URL}/api/v1/students/", params={"page_size": 5})
        if response.status_code == 200:
            students_data = response.json()
            print(f"   ✅ 获取成功，共 {students_data.get('total', 0)} 个学生")
            
            for i, student in enumerate(students_data.get('items', [])):
                print(f"     学生{i+1}: {student.get('grade', '未知')} - {student.get('className', '未知')} - {student.get('name', '未知')}")
        else:
            print(f"   ❌ 获取学生数据失败: {response.status_code}")
        
        # 4. 测试年级筛选的班级搜索
        print("\n4. 测试年级筛选的班级搜索...")
        test_cases = [
            {"grade": "一年级", "description": "筛选一年级学生"},
            {"grade": "二年级", "description": "筛选二年级学生"},
            {"className": "1班", "description": "筛选1班学生"},
            {"className": "2班", "description": "筛选2班学生"},
            {"grade": "一年级", "className": "1班", "description": "筛选一年级1班学生"},
        ]
        
        for test_case in test_cases:
            print(f"\n   测试: {test_case['description']}")
            params = {k: v for k, v in test_case.items() if k != 'description'}
            
            response = session.get(f"{BASE_URL}/api/v1/students/", params=params)
            if response.status_code == 200:
                data = response.json()
                print(f"     ✅ 搜索成功，找到 {data.get('total', 0)} 个学生")
                
                # 显示前2个结果
                for j, student in enumerate(data.get('items', [])[:2]):
                    print(f"       学生{j+1}: {student.get('grade', '未知')} - {student.get('className', '未知')} - {student.get('name', '未知')}")
            else:
                print(f"     ❌ 搜索失败: {response.status_code}")
        
        # 5. 模拟前端班级选项生成逻辑
        print("\n5. 模拟前端班级选项生成...")
        
        # 从班级数据中提取班级编号
        class_numbers_from_classes = set()
        for cls in classes_data.get('items', []):
            class_name = cls.get('className', '')
            # 提取班级编号
            import re
            patterns = [
                r'(\d+班)$',           # 匹配"1班"、"2班"等
                r'主校区(\d+班)$',      # 匹配"主校区1班"等
                r'[一二三四五六七八九]年级(\d+班)$', # 匹配"一年级1班"等
            ]
            
            for pattern in patterns:
                match = re.search(pattern, class_name)
                if match:
                    class_numbers_from_classes.add(match.group(1))
                    break
        
        # 从学生数据中提取班级编号
        class_numbers_from_students = set()
        for student in students_data.get('items', []):
            class_name = student.get('className', '')
            for pattern in patterns:
                match = re.search(pattern, class_name)
                if match:
                    class_numbers_from_students.add(match.group(1))
                    break
        
        all_class_numbers = class_numbers_from_classes.union(class_numbers_from_students)
        
        print(f"   从班级表提取的班级编号: {sorted(class_numbers_from_classes)}")
        print(f"   从学生数据提取的班级编号: {sorted(class_numbers_from_students)}")
        print(f"   合并后的班级编号选项: {sorted(all_class_numbers)}")
        
        # 6. 测试按年级筛选的班级选项
        print("\n6. 测试按年级筛选的班级选项...")
        for grade in ["一年级", "二年级", "三年级"]:
            print(f"\n   年级: {grade}")
            
            # 从班级表中筛选该年级的班级
            grade_classes = []
            for cls in classes_data.get('items', []):
                if cls.get('grade') == grade:
                    class_name = cls.get('className', '')
                    for pattern in patterns:
                        match = re.search(pattern, class_name)
                        if match:
                            grade_classes.append(match.group(1))
                            break
            
            print(f"     该年级的班级编号: {sorted(set(grade_classes))}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

if __name__ == "__main__":
    test_frontend_class_options()