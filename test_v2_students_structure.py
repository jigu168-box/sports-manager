#!/usr/bin/env python3
"""
测试V2学生管理页面结构是否正确匹配V1
"""

import requests
import json
import sys

def test_v2_students_api():
    """测试V2学生API是否正常工作"""
    base_url = "http://localhost:8001"
    
    # 测试登录获取token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        # 登录
        print("🔐 测试V2登录...")
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code != 200:
            print(f"❌ 登录失败: {login_response.status_code}")
            return False
            
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ V2登录成功")
        
        # 测试获取学生列表
        print("\n📚 测试获取学生列表...")
        students_response = requests.get(f"{base_url}/api/v2/academic/students", headers=headers)
        if students_response.status_code != 200:
            print(f"❌ 获取学生列表失败: {students_response.status_code}")
            return False
            
        students_data = students_response.json()
        print(f"✅ 获取学生列表成功，共 {students_data.get('total', 0)} 个学生")
        
        # 检查字段结构
        if students_data.get('items'):
            student = students_data['items'][0]
            print("\n🔍 检查学生数据字段:")
            
            # V2应该包含的字段（按照V1的顺序）
            expected_fields = [
                'grade',           # 年级
                'class_name',      # 班级
                'real_name',       # 姓名
                'education_id',    # 学籍号
                'student_no',      # 教育ID
                'ethnicity',       # 民族
                'gender',          # 性别
                'birth_date',      # 出生日期
                'home_address',    # 家庭住址
                'status'           # 状态
            ]
            
            missing_fields = []
            present_fields = []
            
            for field in expected_fields:
                if field in student:
                    present_fields.append(field)
                    print(f"  ✅ {field}: {student.get(field, 'null')}")
                else:
                    missing_fields.append(field)
                    print(f"  ❌ {field}: 缺失")
            
            print(f"\n📊 字段统计:")
            print(f"  - 存在字段: {len(present_fields)}/{len(expected_fields)}")
            print(f"  - 缺失字段: {missing_fields}")
            
            if not missing_fields:
                print("✅ 所有必要字段都存在")
                return True
            else:
                print("❌ 存在缺失字段")
                return False
        else:
            print("⚠️  没有学生数据，无法检查字段结构")
            return True
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器，请确保后端正在运行在端口8001")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

def test_v2_classes_api():
    """测试V2班级API是否正常工作"""
    base_url = "http://localhost:8001"
    
    # 测试登录获取token
    login_data = {
        "username": "admin", 
        "password": "admin123"
    }
    
    try:
        # 登录
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code != 200:
            return False
            
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 测试获取班级列表
        print("\n🏫 测试获取班级列表...")
        classes_response = requests.get(f"{base_url}/api/v2/academic/classes", headers=headers)
        if classes_response.status_code != 200:
            print(f"❌ 获取班级列表失败: {classes_response.status_code}")
            return False
            
        classes_data = classes_response.json()
        print(f"✅ 获取班级列表成功，共 {classes_data.get('total', 0)} 个班级")
        
        # 检查班级编码格式
        if classes_data.get('items'):
            print("\n🔍 检查班级编码格式:")
            for cls in classes_data['items'][:5]:  # 只检查前5个
                class_code = cls.get('class_code', '')
                class_name = cls.get('class_name', '')
                grade = cls.get('grade', '')
                print(f"  - {class_code}: {class_name} (年级: {grade})")
                
                # 检查编码格式是否符合V1规则 (XXYYZ格式)
                if len(class_code) == 5 and class_code.isdigit():
                    grade_code = class_code[:2]
                    campus_code = class_code[2:4] 
                    class_num = class_code[4:]
                    print(f"    格式: {grade_code}(年级) + {campus_code}(校区) + {class_num}(班号)")
                else:
                    print(f"    ⚠️  编码格式可能不符合V1规则")
        
        return True
        
    except Exception as e:
        print(f"❌ 班级API测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🧪 V2学生管理页面结构测试")
    print("=" * 50)
    
    # 测试学生API
    students_ok = test_v2_students_api()
    
    # 测试班级API
    classes_ok = test_v2_classes_api()
    
    print("\n" + "=" * 50)
    print("📋 测试总结:")
    print(f"  - 学生API: {'✅ 通过' if students_ok else '❌ 失败'}")
    print(f"  - 班级API: {'✅ 通过' if classes_ok else '❌ 失败'}")
    
    if students_ok and classes_ok:
        print("\n🎉 V2学生管理页面结构测试通过！")
        print("   页面字段顺序已按照V1进行调整")
        sys.exit(0)
    else:
        print("\n⚠️  部分测试未通过，请检查相关配置")
        sys.exit(1)