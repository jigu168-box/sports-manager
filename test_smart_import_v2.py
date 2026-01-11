#!/usr/bin/env python3
"""
测试V2智能导入功能
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001/api/v2"
TEST_USER = {"username": "admin", "password": "admin123"}

def test_login():
    """测试登录"""
    print("=== 测试登录 ===")
    response = requests.post(f"{BASE_URL}/auth/login", json=TEST_USER)
    print(f"登录响应状态: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"登录成功: {data.get('message', '')}")
        return data.get('access_token')
    else:
        print(f"登录失败: {response.text}")
        return None

def test_smart_import(token):
    """测试智能导入功能"""
    print("\n=== 测试智能导入功能 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 模拟智能导入数据
    import_data = {
        "students": [
            {
                "real_name": "张三",
                "gender": "male",
                "birth_date": "2015-01-01",
                "grade": "一年级",
                "class_name": "主校区1班",
                "student_no": "G110106202001010001",
                "education_id": "E20200001",
                "ethnicity": "汉族",
                "home_address": "北京市朝阳区",
                "origin": "北京市",
                "id_card": "110106202001010001"
            },
            {
                "real_name": "李四",
                "gender": "female",
                "birth_date": "2015-02-01",
                "grade": "一年级",
                "class_name": "主校区1班",
                "student_no": "G110106202002010002",
                "education_id": "E20200002",
                "ethnicity": "汉族",
                "home_address": "北京市海淀区",
                "origin": "北京市",
                "id_card": "110106202002010002"
            },
            {
                "real_name": "王五",
                "gender": "male",
                "birth_date": "2015-03-01",
                "grade": "二年级",
                "class_name": "分校区2班",
                "student_no": "G110106202003010003",
                "education_id": "E20200003",
                "ethnicity": "汉族",
                "home_address": "北京市西城区",
                "origin": "北京市",
                "id_card": "110106202003010003"
            }
        ],
        "mode": "incremental",
        "auto_create_classes": True
    }
    
    print("发送智能导入请求...")
    response = requests.post(
        f"{BASE_URL}/academic/students/batch-import",
        json=import_data,
        headers=headers
    )
    
    print(f"导入响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("导入成功!")
        print(f"总计处理: {result.get('total', 0)} 条")
        print(f"成功创建: {result.get('created', 0)} 条")
        print(f"成功更新: {result.get('updated', 0)} 条")
        print(f"跳过重复: {result.get('skipped', 0)} 条")
        print(f"处理失败: {result.get('failed', 0)} 条")
        
        if result.get('errors'):
            print("错误详情:")
            for error in result['errors']:
                print(f"  - {error}")
        
        return True
    else:
        print(f"导入失败: {response.text}")
        return False

def test_update_mode(token):
    """测试更新模式"""
    print("\n=== 测试更新模式 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 更新现有学生数据
    import_data = {
        "students": [
            {
                "real_name": "张三（更新）",
                "gender": "male",
                "birth_date": "2015-01-01",
                "grade": "一年级",
                "class_name": "主校区1班",
                "student_no": "G110106202001010001",  # 相同学籍号
                "education_id": "E20200001",
                "ethnicity": "汉族",
                "home_address": "北京市朝阳区（更新地址）",
                "origin": "北京市",
                "id_card": "110106202001010001"
            }
        ],
        "mode": "update",
        "auto_create_classes": False
    }
    
    print("发送更新模式导入请求...")
    response = requests.post(
        f"{BASE_URL}/academic/students/batch-import",
        json=import_data,
        headers=headers
    )
    
    print(f"更新响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("更新成功!")
        print(f"总计处理: {result.get('total', 0)} 条")
        print(f"成功更新: {result.get('updated', 0)} 条")
        return True
    else:
        print(f"更新失败: {response.text}")
        return False

def test_get_students(token):
    """获取学生列表验证结果"""
    print("\n=== 验证导入结果 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/academic/students/", headers=headers)
    print(f"获取学生列表状态: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        students = data.get('items', [])
        print(f"当前学生总数: {len(students)}")
        
        for student in students[:5]:  # 显示前5个学生
            print(f"  - {student.get('real_name', '')} ({student.get('student_no', '')})")
        
        return True
    else:
        print(f"获取学生列表失败: {response.text}")
        return False

def main():
    """主测试函数"""
    print("开始测试V2智能导入功能...")
    
    # 登录获取token
    token = test_login()
    if not token:
        print("登录失败，无法继续测试")
        return
    
    # 测试智能导入
    if test_smart_import(token):
        print("✅ 智能导入测试通过")
    else:
        print("❌ 智能导入测试失败")
        return
    
    # 测试更新模式
    if test_update_mode(token):
        print("✅ 更新模式测试通过")
    else:
        print("❌ 更新模式测试失败")
    
    # 验证结果
    if test_get_students(token):
        print("✅ 结果验证通过")
    else:
        print("❌ 结果验证失败")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    main()