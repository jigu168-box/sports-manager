#!/usr/bin/env python3
"""
测试V2班级管理中的问题
1. 班级名称列显示问题
2. 年级字段映射错误
3. 人数统计不准确
"""

import requests
import json

BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """测试登录获取token"""
    print("=== 测试V2登录 ===")
    
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            print(f"登录成功，获取到token")
            return token
        else:
            print(f"登录失败: {response.text}")
            return None
    except Exception as e:
        print(f"登录请求失败: {e}")
        return None

def test_class_management_issues(token):
    """测试班级管理中的问题"""
    print("\n=== 测试班级管理问题 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取班级列表
        response = requests.get(f"{API_BASE}/academic/classes", headers=headers)
        print(f"获取班级列表: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            classes = result.get("items", [])
            total = result.get("total", 0)
            
            print(f"获取到 {len(classes)} 个班级，总数: {total}")
            
            # 分析问题
            print("\n=== 问题分析 ===")
            
            for i, cls in enumerate(classes[:5]):  # 只检查前5个班级
                print(f"\n班级 {i+1}:")
                print(f"  ID: {cls.get('id')}")
                print(f"  班级编码: {cls.get('class_code')}")
                print(f"  班级名称: {cls.get('class_name')}")
                print(f"  年级字段: {cls.get('grade')} (grade)")
                print(f"  年级级别: {cls.get('grade_level')} (grade_level)")
                print(f"  学生数量: {cls.get('student_count')} (student_count)")
                print(f"  当前学生数: {cls.get('current_student_count')} (current_student_count)")
                print(f"  最大学生数: {cls.get('max_student_count')} (max_student_count)")
                
                # 问题1: 班级名称显示问题
                class_name = cls.get('class_name', '')
                if '一年级' in class_name or '二年级' in class_name or '高二' in class_name:
                    print(f"  ❌ 问题1: 班级名称包含年级信息 '{class_name}'，应该简化为不含年级的格式")
                else:
                    print(f"  ✅ 班级名称格式正确")
                
                # 问题2: 年级字段映射错误
                grade = cls.get('grade')
                grade_level = cls.get('grade_level')
                class_code = cls.get('class_code', '')
                
                if class_code and len(class_code) == 5:
                    # 从班级编码解析正确的年级
                    grade_code = class_code[:2]
                    expected_grade_mapping = {
                        '11': '一年级', '12': '二年级', '13': '三年级',
                        '14': '四年级', '15': '五年级', '16': '六年级',
                        '21': '初一', '22': '初二', '23': '初三',
                        '31': '高一', '32': '高二', '33': '高三'
                    }
                    expected_grade = expected_grade_mapping.get(grade_code, f'年级{grade_code}')
                    
                    # 检查年级映射是否正确
                    if grade != expected_grade:
                        print(f"  ❌ 问题2: 年级映射错误")
                        print(f"      班级编码: {class_code} -> 应该是: {expected_grade}")
                        print(f"      当前显示: {grade}")
                        print(f"      年级级别: {grade_level}")
                    else:
                        print(f"  ✅ 年级映射正确: {grade}")
                
                # 问题3: 人数统计问题
                student_count = cls.get('student_count', 0)
                current_student_count = cls.get('current_student_count', 0)
                
                if student_count != current_student_count:
                    print(f"  ⚠️  问题3: 人数统计不一致")
                    print(f"      实时计算: {student_count}")
                    print(f"      存储字段: {current_student_count}")
                else:
                    print(f"  ✅ 人数统计一致: {student_count}")
            
            return True
        else:
            print(f"获取班级列表失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"测试班级管理问题异常: {e}")
        return False

def test_class_code_parsing(token):
    """测试班级编码解析功能"""
    print("\n=== 测试班级编码解析 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试用例
    test_codes = ["11011", "11012", "12011", "31013"]
    
    for code in test_codes:
        try:
            response = requests.get(f"{API_BASE}/academic/classes/codes/parse/{code}", headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                print(f"编码 {code}:")
                print(f"  完整名称: {result.get('full_name')}")
                print(f"  年级名称: {result.get('grade_name')}")
                print(f"  校区名称: {result.get('campus_name')}")
                print(f"  班级名称: {result.get('class_name')}")
            else:
                print(f"解析编码 {code} 失败: {response.text}")
                
        except Exception as e:
            print(f"解析编码 {code} 异常: {e}")

def test_student_count_accuracy(token):
    """测试学生数量统计准确性"""
    print("\n=== 测试学生数量统计准确性 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取班级列表
        classes_response = requests.get(f"{API_BASE}/academic/classes", headers=headers)
        
        if classes_response.status_code == 200:
            classes_result = classes_response.json()
            classes = classes_result.get("items", [])
            
            # 获取学生列表
            students_response = requests.get(f"{API_BASE}/academic/students", headers=headers)
            
            if students_response.status_code == 200:
                students_result = students_response.json()
                students = students_result.get("items", [])
                
                # 统计每个班级的实际学生数
                class_student_count = {}
                for student in students:
                    class_id = student.get('class_id')
                    if class_id:
                        class_student_count[class_id] = class_student_count.get(class_id, 0) + 1
                
                print("班级学生数量对比:")
                for cls in classes[:5]:  # 只检查前5个班级
                    class_id = cls.get('id')
                    reported_count = cls.get('student_count', 0)
                    actual_count = class_student_count.get(class_id, 0)
                    
                    print(f"班级 {cls.get('class_name', '未知')} (ID: {class_id}):")
                    print(f"  API报告数量: {reported_count}")
                    print(f"  实际学生数量: {actual_count}")
                    
                    if reported_count != actual_count:
                        print(f"  ❌ 数量不匹配，差异: {abs(reported_count - actual_count)}")
                    else:
                        print(f"  ✅ 数量匹配")
            else:
                print(f"获取学生列表失败: {students_response.text}")
        else:
            print(f"获取班级列表失败: {classes_response.text}")
            
    except Exception as e:
        print(f"测试学生数量统计异常: {e}")

def main():
    """主测试函数"""
    print("V2班级管理问题诊断")
    print("=" * 50)
    
    # 1. 登录
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌，终止测试")
        return
    
    # 2. 测试班级管理问题
    test_class_management_issues(token)
    
    # 3. 测试班级编码解析
    test_class_code_parsing(token)
    
    # 4. 测试学生数量统计准确性
    test_student_count_accuracy(token)
    
    print("\n" + "=" * 50)
    print("问题诊断完成")
    
    print("\n=== 问题总结 ===")
    print("1. 班级名称显示: 需要简化为不包含年级的格式")
    print("2. 年级字段映射: 需要从班级编码正确解析年级")
    print("3. 人数统计: 需要确保实时计算和存储字段一致")

if __name__ == "__main__":
    main()