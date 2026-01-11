#!/usr/bin/env python3
"""
调试学生更新功能
"""

import requests
import json

def test_student_update():
    """测试学生更新功能"""
    base_url = "http://localhost:8001"
    
    # 登录获取token
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        print("🔐 登录获取token...")
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code != 200:
            print(f"❌ 登录失败: {login_response.status_code}")
            print(f"响应: {login_response.text}")
            return False
            
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")
        
        # 获取第一个学生用于测试
        print("\n📚 获取学生列表...")
        students_response = requests.get(f"{base_url}/api/v2/academic/students?page_size=1", headers=headers)
        if students_response.status_code != 200:
            print(f"❌ 获取学生列表失败: {students_response.status_code}")
            return False
            
        students_data = students_response.json()
        if not students_data.get('items'):
            print("❌ 没有学生数据可供测试")
            return False
            
        student = students_data['items'][0]
        student_id = student['id']
        print(f"✅ 获取到测试学生: {student['real_name']} (ID: {student_id})")
        
        # 显示当前学生信息
        print(f"\n📋 当前学生信息:")
        for key, value in student.items():
            print(f"  {key}: {value}")
        
        # 准备更新数据
        update_data = {
            "real_name": student.get('real_name', '测试学生'),
            "gender": student.get('gender', 'male'),
            "birth_date": student.get('birth_date', '2010-01-01'),
            "ethnicity": "汉族",
            "education_id": student.get('education_id'),
            "student_no": student.get('student_no'),
            "home_address": "测试地址更新",
            "id_card": "110101200001011234",
            "status": "active"
        }
        
        print(f"\n📝 准备更新数据:")
        for key, value in update_data.items():
            print(f"  {key}: {value}")
        
        # 执行更新
        print(f"\n🔄 执行学生更新...")
        update_response = requests.put(
            f"{base_url}/api/v2/academic/students/{student_id}", 
            json=update_data, 
            headers=headers
        )
        
        print(f"更新响应状态码: {update_response.status_code}")
        print(f"更新响应内容: {update_response.text}")
        
        if update_response.status_code == 200:
            print("✅ 学生更新成功")
            updated_student = update_response.json()
            print(f"\n📋 更新后学生信息:")
            for key, value in updated_student.items():
                print(f"  {key}: {value}")
            return True
        else:
            print(f"❌ 学生更新失败")
            try:
                error_detail = update_response.json()
                print(f"错误详情: {error_detail}")
            except:
                print(f"原始错误响应: {update_response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

def test_student_schema():
    """测试学生schema字段"""
    print("\n🔍 检查学生更新schema字段:")
    
    expected_fields = [
        'real_name',      # 姓名
        'gender',         # 性别
        'birth_date',     # 出生日期
        'ethnicity',      # 民族
        'id_card',        # 身份证号
        'education_id',   # 教育ID
        'student_no',     # 学号
        'home_address',   # 家庭住址
        'health_status',  # 健康状态
        'allergy_info',   # 过敏信息
        'special_notes',  # 特殊备注
        'status'          # 状态
    ]
    
    print("StudentUpdate schema应包含的字段:")
    for field in expected_fields:
        print(f"  ✓ {field}")
    
    print("\n前端表单字段映射:")
    frontend_mapping = {
        'real_name': 'real_name',           # 姓名
        'gender': 'gender',                 # 性别  
        'birth_date': 'birth_date',         # 出生日期
        'ethnicity': 'ethnicity',           # 民族
        'id_card': 'id_card',              # 身份证号
        'education_id': 'education_id',     # 学籍号
        'student_no': 'student_no',         # 教育ID
        'home_address': 'home_address',     # 家庭住址
        'phone': '(不在schema中)',          # 联系电话
        'status': 'status'                  # 状态
    }
    
    for frontend_field, backend_field in frontend_mapping.items():
        print(f"  {frontend_field} -> {backend_field}")

if __name__ == "__main__":
    print("🧪 学生更新功能调试")
    print("=" * 50)
    
    # 检查schema字段
    test_student_schema()
    
    # 测试更新功能
    success = test_student_update()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 学生更新测试通过！")
    else:
        print("⚠️  学生更新测试失败，请检查相关配置")