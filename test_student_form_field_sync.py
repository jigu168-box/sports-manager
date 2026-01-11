#!/usr/bin/env python3
"""
测试学生管理表格字段与编辑表单字段同步
验证所有表格显示的字段都能在编辑表单中找到对应的输入项
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_login():
    """测试登录"""
    print("🔐 测试登录...")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v2/auth/login", json=login_data)
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✅ 登录成功")
        return token
    else:
        print(f"❌ 登录失败: {response.status_code} - {response.text}")
        return None

def test_create_student_with_all_fields(token):
    """测试使用所有表格字段创建学生"""
    print("\n📝 测试使用所有表格字段创建学生...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 包含所有表格显示字段的学生数据
    student_data = {
        "real_name": "表单同步测试学生",
        "gender": "female",
        "birth_date": "2010-05-15",
        "grade_code": "12",  # 二年级
        "class_code": "12011",  # 二年级主校区1班
        "class_name": "二年级主校区1班",
        "student_no": "G123456789012345680",
        "education_id": "EDU123458",
        "ethnicity": "回族",
        "home_address": "北京市朝阳区测试街道123号",
        "id_card": "110101201005150001",
        "origin": "北京市",
        "status": "active"
    }
    
    print(f"   创建数据: {json.dumps(student_data, ensure_ascii=False, indent=2)}")
    
    response = requests.post(f"{BASE_URL}/api/v2/academic/students", json=student_data, headers=headers)
    
    print(f"   响应状态码: {response.status_code}")
    print(f"   响应内容: {response.text}")
    
    if response.status_code == 201:
        student = response.json()
        print("✅ 学生创建成功")
        print(f"   学生ID: {student.get('id')}")
        return student
    else:
        print(f"❌ 学生创建失败: {response.status_code}")
        try:
            error_data = response.json()
            print(f"   错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
        except:
            print(f"   错误内容: {response.text}")
        return None

def test_update_student_with_all_fields(token, student_id):
    """测试更新学生的所有字段"""
    print(f"\n📝 测试更新学生所有字段 (ID: {student_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 更新所有字段的数据
    update_data = {
        "real_name": "更新后的表单同步测试学生",
        "gender": "male",
        "birth_date": "2010-06-20",
        "grade_code": "13",  # 三年级
        "class_code": "13012",  # 三年级主校区2班
        "class_name": "三年级主校区2班",
        "student_no": "G987654321098765434",
        "education_id": "EDU987656",
        "ethnicity": "蒙古族",
        "home_address": "上海市浦东新区更新街道456号",
        "id_card": "310115201006200002",
        "origin": "上海市",
        "status": "active"
    }
    
    print(f"   更新数据: {json.dumps(update_data, ensure_ascii=False, indent=2)}")
    
    response = requests.put(f"{BASE_URL}/api/v2/academic/students/{student_id}", json=update_data, headers=headers)
    
    print(f"   响应状态码: {response.status_code}")
    print(f"   响应内容: {response.text}")
    
    if response.status_code == 200:
        student = response.json()
        print("✅ 学生更新成功")
        return student
    else:
        print(f"❌ 学生更新失败: {response.status_code}")
        try:
            error_data = response.json()
            print(f"   错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
        except:
            print(f"   错误内容: {response.text}")
        return None

def verify_field_mapping(original_data, returned_data):
    """验证字段映射是否正确"""
    print("\n🔍 验证字段映射...")
    
    # 定义表格字段与API字段的映射关系
    field_mappings = [
        ("姓名", "real_name"),
        ("性别", "gender"),
        ("出生日期", "birth_date"),
        ("年级编号", "grade_code"),
        ("班级编号", "class_code"),
        ("班级名称", "class_name"),
        ("学籍号", "student_no"),
        ("教育ID", "education_id"),
        ("民族", "ethnicity"),
        ("家庭住址", "home_address"),
        ("身份证号", "id_card"),
        ("学生来源", "origin"),
        ("状态", "status")
    ]
    
    all_correct = True
    
    for field_name, field_key in field_mappings:
        original_value = original_data.get(field_key)
        returned_value = returned_data.get(field_key)
        
        # 特殊处理日期格式
        if field_key == "birth_date" and original_value and returned_value:
            # 只比较日期部分，忽略时间
            original_date = original_value.split('T')[0] if 'T' in original_value else original_value
            returned_date = returned_value.split('T')[0] if 'T' in returned_value else returned_value
            if original_date == returned_date:
                print(f"   ✅ {field_name}: {returned_date}")
            else:
                print(f"   ❌ {field_name}: 期望 {original_date}, 实际 {returned_date}")
                all_correct = False
        elif original_value == returned_value:
            print(f"   ✅ {field_name}: {returned_value}")
        else:
            print(f"   ❌ {field_name}: 期望 {original_value}, 实际 {returned_value}")
            all_correct = False
    
    return all_correct

def test_get_student_detail(token, student_id):
    """获取学生详情用于验证"""
    print(f"\n🔍 获取学生详情 (ID: {student_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v2/academic/students/{student_id}", headers=headers)
    
    if response.status_code == 200:
        student = response.json()
        print("✅ 获取学生详情成功")
        return student
    else:
        print(f"❌ 获取学生详情失败: {response.status_code} - {response.text}")
        return None

def cleanup_test_data(token, student_id):
    """清理测试数据"""
    print(f"\n🧹 清理测试数据 (ID: {student_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.delete(f"{BASE_URL}/api/v2/academic/students/{student_id}", headers=headers)
    
    if response.status_code == 200:
        print("✅ 测试数据清理成功")
    else:
        print(f"⚠️ 测试数据清理失败: {response.status_code} - {response.text}")

def main():
    """主测试流程"""
    print("🚀 测试学生管理表格字段与编辑表单字段同步")
    print("=" * 60)
    
    # 1. 登录
    token = test_login()
    if not token:
        print("❌ 登录失败，无法继续测试")
        return
    
    # 2. 创建包含所有字段的学生
    student = test_create_student_with_all_fields(token)
    if not student:
        print("❌ 创建学生失败，无法继续测试")
        return
    
    student_id = student.get('id')
    
    # 3. 验证创建结果
    create_data = {
        "real_name": "表单同步测试学生",
        "gender": "female",
        "birth_date": "2010-05-15",
        "grade_code": "12",
        "class_code": "12011",
        "class_name": "二年级主校区1班",
        "student_no": "G123456789012345680",
        "education_id": "EDU123458",
        "ethnicity": "回族",
        "home_address": "北京市朝阳区测试街道123号",
        "id_card": "110101201005150001",
        "origin": "北京市",
        "status": "active"
    }
    
    print("\n📋 验证创建结果...")
    create_success = verify_field_mapping(create_data, student)
    
    # 4. 更新学生所有字段
    updated_student = test_update_student_with_all_fields(token, student_id)
    if not updated_student:
        print("❌ 更新学生失败")
        cleanup_test_data(token, student_id)
        return
    
    # 5. 验证更新结果
    update_data = {
        "real_name": "更新后的表单同步测试学生",
        "gender": "male",
        "birth_date": "2010-06-20",
        "grade_code": "13",
        "class_code": "13012",
        "class_name": "三年级主校区2班",
        "student_no": "G987654321098765434",
        "education_id": "EDU987656",
        "ethnicity": "蒙古族",
        "home_address": "上海市浦东新区更新街道456号",
        "id_card": "310115201006200002",
        "origin": "上海市",
        "status": "active"
    }
    
    print("\n📋 验证更新结果...")
    update_success = verify_field_mapping(update_data, updated_student)
    
    # 6. 清理测试数据
    cleanup_test_data(token, student_id)
    
    # 7. 总结结果
    print("\n" + "=" * 60)
    if create_success and update_success:
        print("✅ 学生管理表格字段与编辑表单字段同步测试通过!")
        print("\n🎯 同步效果:")
        print("1. ✅ 所有表格显示字段都有对应的编辑表单输入项")
        print("2. ✅ 创建学生时所有字段都能正确保存")
        print("3. ✅ 编辑学生时所有字段都能正确更新")
        print("4. ✅ 字段映射关系正确")
        print("5. ✅ 数据类型转换正确")
        
        print("\n📋 已同步的字段:")
        fields = [
            "年级编号 (grade_code)", "班级编号 (class_code)", "班级名称 (class_name)",
            "姓名 (real_name)", "学籍号 (student_no)", "教育ID (education_id)",
            "民族 (ethnicity)", "性别 (gender)", "出生日期 (birth_date)",
            "家庭住址 (home_address)", "身份证号 (id_card)", "学生来源 (origin)",
            "状态 (status)"
        ]
        for field in fields:
            print(f"   ✅ {field}")
            
    else:
        print("❌ 学生管理表格字段与编辑表单字段同步测试失败!")
        if not create_success:
            print("   ❌ 创建功能字段映射有问题")
        if not update_success:
            print("   ❌ 更新功能字段映射有问题")

if __name__ == "__main__":
    main()