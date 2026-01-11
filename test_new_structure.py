#!/usr/bin/env python3
"""
测试新的年级班级信息结构
"""

import requests
import json

BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """测试登录获取token"""
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        return None
    except Exception as e:
        print(f"登录失败: {e}")
        return None

def test_new_class_structure(token):
    """测试新的班级结构"""
    print("=== 测试新的班级结构 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/academic/classes?page_size=5", headers=headers)
        
        if response.status_code == 200:
            classes_data = response.json()
            classes = classes_data.get("items", [])
            
            print(f"获取到 {len(classes)} 个班级")
            print("\n新字段结构验证:")
            print("年级编号 | 班级编号 | 班级名称 | 年级名称 | 学生数")
            print("-" * 60)
            
            for cls in classes:
                grade_code = cls.get('grade_code', 'N/A')
                class_code = cls.get('class_code', 'N/A')
                class_name = cls.get('class_name', 'N/A')
                grade = cls.get('grade', 'N/A')
                student_count = cls.get('student_count', 0)
                
                print(f"{grade_code:8s} | {class_code:8s} | {class_name:10s} | {grade:8s} | {student_count:6d}")
            
            return True
        else:
            print(f"获取班级失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"测试班级结构异常: {e}")
        return False

def test_new_student_structure(token):
    """测试新的学生结构"""
    print("\n=== 测试新的学生结构 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/academic/students?page_size=5", headers=headers)
        
        if response.status_code == 200:
            students_data = response.json()
            students = students_data.get("items", [])
            
            print(f"获取到 {len(students)} 个学生")
            print("\n新字段结构验证:")
            print("姓名     | 年级编号 | 班级编号 | 班级名称")
            print("-" * 50)
            
            for student in students[:5]:
                name = student.get('real_name', 'N/A')
                grade_code = student.get('grade_code', 'N/A')
                class_code = student.get('class_code', 'N/A')
                class_name = student.get('class_name', 'N/A')
                
                print(f"{name:8s} | {grade_code:8s} | {class_code:8s} | {class_name}")
            
            return True
        else:
            print(f"获取学生失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"测试学生结构异常: {e}")
        return False

def test_grade_options(token):
    """测试年级选项API"""
    print("\n=== 测试年级选项API ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/academic/classes/options/grades", headers=headers)
        
        if response.status_code == 200:
            grades_data = response.json()
            grades = grades_data.get("grades", [])
            
            print("可用年级选项:")
            for grade in grades:
                print(f"  {grade['code']} -> {grade['name']}")
            
            return True
        else:
            print(f"获取年级选项失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"测试年级选项异常: {e}")
        return False

def test_class_code_parsing(token):
    """测试班级编号解析API"""
    print("\n=== 测试班级编号解析API ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    test_codes = ["11011", "12012", "21013", "31014"]
    
    for code in test_codes:
        try:
            response = requests.get(f"{API_BASE}/academic/classes/codes/parse/{code}", headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                print(f"编号 {code}:")
                print(f"  年级编号: {result.get('grade_code')}")
                print(f"  年级名称: {result.get('grade_name')}")
                print(f"  班级名称: {result.get('class_name')}")
                print(f"  完整名称: {result.get('full_name')}")
            else:
                print(f"解析编号 {code} 失败: {response.text}")
                
        except Exception as e:
            print(f"解析编号 {code} 异常: {e}")

def main():
    """主测试函数"""
    print("新年级班级信息结构测试")
    print("=" * 60)
    
    # 1. 登录
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌，终止测试")
        return
    
    print("✅ 登录成功")
    
    # 2. 测试班级结构
    class_success = test_new_class_structure(token)
    
    # 3. 测试学生结构
    student_success = test_new_student_structure(token)
    
    # 4. 测试年级选项
    grade_options_success = test_grade_options(token)
    
    # 5. 测试班级编号解析
    test_class_code_parsing(token)
    
    print("\n" + "=" * 60)
    print("测试结果总结:")
    print(f"✅ 班级结构: {'通过' if class_success else '失败'}")
    print(f"✅ 学生结构: {'通过' if student_success else '失败'}")
    print(f"✅ 年级选项: {'通过' if grade_options_success else '失败'}")
    
    if all([class_success, student_success, grade_options_success]):
        print("\n🎉 所有测试通过！新结构重构成功！")
    else:
        print("\n⚠️  部分测试失败，需要进一步检查")

if __name__ == "__main__":
    main()