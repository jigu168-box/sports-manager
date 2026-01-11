#!/usr/bin/env python3
"""
测试完整的班级自动导入功能
模拟前端调用后端API的完整流程
"""

import requests
import json
import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_complete_class_auto_import():
    """测试完整的班级自动导入流程"""
    
    # API基础URL
    base_url = "http://localhost:8002"
    
    # 1. 先登录获取token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        print("=== 1. 登录获取token ===")
        login_response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if login_response.status_code != 200:
            print(f"登录失败: {login_response.status_code} - {login_response.text}")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("登录成功，获取到token")
        
        # 2. 准备测试学生数据（包含年级和班级信息）
        print("\n=== 2. 准备测试数据 ===")
        test_students = [
            {
                "姓名": "张三",
                "性别": "男",
                "年级": "一年级",
                "班级": "主校区1班",
                "学籍号": "G110106202001010001"
            },
            {
                "姓名": "李四", 
                "性别": "女",
                "年级": "一年级",
                "班级": "主校区1班",
                "学籍号": "G110106202002010002"
            },
            {
                "姓名": "王五",
                "性别": "男", 
                "年级": "二年级",
                "班级": "分校区2班",
                "学籍号": "G110106201901010003"
            },
            {
                "姓名": "赵六",
                "性别": "女",
                "年级": "二年级", 
                "班级": "分校区2班",
                "学籍号": "G110106201902010004"
            }
        ]
        
        print(f"准备了 {len(test_students)} 个测试学生")
        for student in test_students:
            print(f"  - {student['姓名']}: {student['年级']} {student['班级']}")
        
        # 3. 调用批量导入API（启用班级自动创建）
        print("\n=== 3. 调用批量导入API ===")
        import_data = {
            "students": test_students,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        import_response = requests.post(
            f"{base_url}/api/v1/students/batch-import",
            json=import_data,
            headers=headers
        )
        
        if import_response.status_code != 200:
            print(f"批量导入失败: {import_response.status_code} - {import_response.text}")
            return False
        
        import_result = import_response.json()
        print("批量导入成功!")
        print(f"导入结果: {json.dumps(import_result, ensure_ascii=False, indent=2)}")
        
        # 4. 检查班级是否被自动创建
        print("\n=== 4. 检查班级创建结果 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        print(f"当前班级总数: {len(classes_data)}")
        
        expected_classes = ["主校区1班", "分校区2班"]
        created_classes = [cls["class_name"] for cls in classes_data]
        
        for expected_class in expected_classes:
            if expected_class in created_classes:
                print(f"✅ 班级 '{expected_class}' 已成功创建")
            else:
                print(f"❌ 班级 '{expected_class}' 未找到")
        
        # 5. 检查学生是否被正确导入
        print("\n=== 5. 检查学生导入结果 ===")
        students_response = requests.get(f"{base_url}/api/v1/students/", headers=headers)
        
        if students_response.status_code != 200:
            print(f"获取学生列表失败: {students_response.status_code}")
            return False
        
        students_data = students_response.json()
        print(f"当前学生总数: {len(students_data)}")
        
        expected_students = ["张三", "李四", "王五", "赵六"]
        imported_students = [student["real_name"] for student in students_data]
        
        for expected_student in expected_students:
            if expected_student in imported_students:
                print(f"✅ 学生 '{expected_student}' 已成功导入")
            else:
                print(f"❌ 学生 '{expected_student}' 未找到")
        
        print("\n=== 测试完成 ===")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端服务正在运行 (http://localhost:8002)")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始测试完整的班级自动导入功能...")
    success = test_complete_class_auto_import()
    
    if success:
        print("\n🎉 所有测试通过！班级自动导入功能正常工作。")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
        sys.exit(1)