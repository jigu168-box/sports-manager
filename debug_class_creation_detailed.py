#!/usr/bin/env python3
"""
详细调试班级创建过程
"""

import sys
import os
import requests
import json

# 添加backend路径
sys.path.insert(0, 'backend')

from import_service import StudentNumberParser

def test_v1_parser():
    """测试V1编码解析器"""
    print("=" * 60)
    print("V1编码解析器测试")
    print("=" * 60)
    
    parser = StudentNumberParser()
    test_cases = ["11011", "11012", "22011"]
    
    for student_no in test_cases:
        print(f"\n🔍 测试学籍号: {student_no}")
        result = parser.parse_student_number(student_no)
        
        print(f"  解析结果:")
        print(f"    - 是否有效: {result.is_valid}")
        print(f"    - 格式类型: {result.format_type.value}")
        print(f"    - 年级编号: {result.grade_code}")
        print(f"    - 班级序号: {result.class_number}")
        print(f"    - 学段: {result.segment}")
        print(f"    - 年级: {result.grade_level}")
        print(f"    - 校区代码: {result.campus_code}")
        print(f"    - 校区名称: {result.campus_name}")
        
        if result.is_valid:
            # 测试班级名称生成
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level,
                result.campus_name,
                result.class_number
            )
            print(f"    - 生成班级名称: {class_name}")
        else:
            print(f"    - 错误信息: {result.error_message}")

def test_class_creation_api():
    """测试班级创建API"""
    print("\n" + "=" * 60)
    print("班级创建API测试")
    print("=" * 60)
    
    # 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return
        
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 测试单个学生导入
        test_student = {
            "姓名": "测试学生",
            "学籍号": "11011",
            "性别": "男",
            "民族": "汉族"
        }
        
        print(f"\n📤 测试单个学生导入...")
        
        # 1. 上传文件
        import pandas as pd
        df = pd.DataFrame([test_student])
        excel_file = "debug_test.xlsx"
        df.to_excel(excel_file, index=False)
        
        with open(excel_file, 'rb') as f:
            files = {'file': (excel_file, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            response = requests.post(
                f"{base_url}/api/v2/academic/students/upload-file",
                headers=headers,
                files=files
            )
        
        if response.status_code != 200:
            print(f"❌ 文件上传失败: {response.status_code} - {response.text}")
            return
        
        result = response.json()
        students_data = result.get('students', [])
        print(f"✅ 文件上传成功，解析到 {len(students_data)} 个学生")
        
        # 2. 批量导入
        import_data = {
            "students": students_data,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        print(f"📥 开始批量导入...")
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data
        )
        
        if response.status_code != 200:
            print(f"❌ 批量导入失败: {response.status_code} - {response.text}")
            return
        
        result = response.json()
        print(f"✅ 批量导入成功: {result.get('message', 'Unknown')}")
        
        # 3. 检查创建的班级
        print(f"\n🔍 检查创建的班级...")
        response = requests.get(f"{base_url}/api/v2/academic/classes/", headers=headers)
        
        if response.status_code == 200:
            classes = response.json().get('items', [])
            print(f"📋 找到 {len(classes)} 个班级:")
            for cls in classes:
                print(f"  - 班级名称: {cls.get('class_name', 'Unknown')}")
                print(f"    班级编号: {cls.get('class_code', 'Unknown')}")
                print(f"    年级编号: {cls.get('grade_code', 'Unknown')}")
                print(f"    年级名称: {cls.get('grade', 'Unknown')}")
                print(f"    学生数量: {cls.get('current_student_count', 0)}")
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
        
        # 4. 检查学生信息
        print(f"\n🔍 检查学生信息...")
        response = requests.get(f"{base_url}/api/v2/academic/students/", headers=headers)
        
        if response.status_code == 200:
            students = response.json().get('items', [])
            print(f"👥 找到 {len(students)} 个学生:")
            for student in students:
                print(f"  - 姓名: {student.get('name', 'Unknown')}")
                print(f"    学籍号: {student.get('student_no', 'Unknown')}")
                print(f"    班级名称: {student.get('class_name', 'None')}")
                print(f"    年级: {student.get('grade', 'None')}")
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
        
        # 清理测试文件
        try:
            os.remove(excel_file)
        except:
            pass
        
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("V1编码班级创建详细调试")
    
    # 1. 测试解析器
    test_v1_parser()
    
    # 2. 测试API
    test_class_creation_api()

if __name__ == "__main__":
    main()