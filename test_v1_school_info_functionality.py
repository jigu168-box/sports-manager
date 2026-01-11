#!/usr/bin/env python3
"""
测试V1学校信息功能是否正常工作
验证学校类型设置和相关逻辑功能
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v1"

def test_login():
    """测试登录获取token"""
    print("=== 测试V1登录 ===")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        print(f"登录响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            print(f"登录成功，获取到token: {token[:20]}...")
            return token
        else:
            print(f"登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"登录请求失败: {e}")
        return None

def test_get_school_info(token):
    """测试获取学校信息"""
    print("\n=== 测试获取学校信息 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/school/info", headers=headers)
        print(f"获取学校信息响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"学校信息: {json.dumps(result, ensure_ascii=False, indent=2)}")
            
            # 检查关键字段
            school_name = result.get("schoolName", "未设置")
            school_level = result.get("schoolLevel", "未设置")
            principal = result.get("principal", "未设置")
            
            print(f"\n关键信息:")
            print(f"  学校名称: {school_name}")
            print(f"  学校类型: {school_level}")
            print(f"  校长姓名: {principal}")
            
            return result
        else:
            print(f"获取学校信息失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"获取学校信息请求失败: {e}")
        return None

def test_update_school_info(token):
    """测试更新学校信息"""
    print("\n=== 测试更新学校信息 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试数据
    update_data = {
        "schoolName": "测试体育教学学校",
        "schoolLevel": "middle",  # 设置为初中
        "principal": "张校长",
        "establishedYear": 2000,
        "phone": "010-12345678",
        "email": "test@school.edu.cn",
        "address": "北京市朝阳区测试街道123号",
        "description": "这是一所专注于体育教学的优秀学校",
        "totalStudents": 500,
        "totalTeachers": 50,
        "campusArea": "10000",
        "buildingArea": "5000"
    }
    
    try:
        response = requests.put(f"{API_BASE}/school/info", json=update_data, headers=headers)
        print(f"更新学校信息响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"更新结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return True
        else:
            print(f"更新学校信息失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"更新学校信息请求失败: {e}")
        return False

def test_school_level_persistence(token):
    """测试学校类型持久化"""
    print("\n=== 测试学校类型持久化 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试不同的学校类型
    school_types = [
        ("primary", "小学"),
        ("middle", "初中"),
        ("high", "高中"),
        ("combined", "九年一贯制"),
        ("complete", "完全中学")
    ]
    
    for school_type, type_name in school_types:
        print(f"\n测试 {type_name} ({school_type})...")
        
        # 更新学校类型
        update_data = {
            "schoolLevel": school_type,
            "schoolName": f"测试{type_name}"
        }
        
        try:
            # 更新
            response = requests.put(f"{API_BASE}/school/info", json=update_data, headers=headers)
            if response.status_code != 200:
                print(f"  ❌ 更新失败: {response.text}")
                continue
            
            # 验证
            response = requests.get(f"{API_BASE}/school/info", headers=headers)
            if response.status_code == 200:
                result = response.json()
                saved_level = result.get("schoolLevel")
                saved_name = result.get("schoolName")
                
                if saved_level == school_type:
                    print(f"  ✅ {type_name} 保存成功")
                    print(f"     学校名称: {saved_name}")
                    print(f"     学校类型: {saved_level}")
                else:
                    print(f"  ❌ {type_name} 保存失败，期望 '{school_type}'，实际 '{saved_level}'")
            else:
                print(f"  ❌ 验证失败: {response.text}")
                
        except Exception as e:
            print(f"  ❌ 测试异常: {e}")

def test_grade_logic_based_on_school_type(token):
    """测试基于学校类型的年级逻辑"""
    print("\n=== 测试年级逻辑 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 设置学校类型为小学
    update_data = {"schoolLevel": "primary"}
    
    try:
        response = requests.put(f"{API_BASE}/school/info", json=update_data, headers=headers)
        if response.status_code == 200:
            print("✅ 学校类型设置为小学成功")
            
            # 获取学生列表，检查年级过滤
            response = requests.get(f"{API_BASE}/students", headers=headers)
            if response.status_code == 200:
                result = response.json()
                students = result.get("students", [])
                print(f"✅ 获取到 {len(students)} 个学生")
                
                # 检查年级分布
                grades = {}
                for student in students:
                    grade = student.get("grade", "未知")
                    grades[grade] = grades.get(grade, 0) + 1
                
                print("年级分布:")
                for grade, count in grades.items():
                    print(f"  {grade}: {count}人")
                    
            else:
                print(f"❌ 获取学生列表失败: {response.text}")
        else:
            print(f"❌ 设置学校类型失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试年级逻辑异常: {e}")

def test_frontend_access():
    """测试前端页面访问"""
    print("\n=== 测试前端页面访问 ===")
    
    try:
        # 测试学校信息页面是否可访问
        response = requests.get(f"{BASE_URL}/school-info")
        print(f"学校信息页面访问状态: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ 学校信息页面可正常访问")
            
            # 检查页面内容是否包含关键元素
            content = response.text
            if "学校信息管理" in content:
                print("✅ 页面包含学校信息管理标题")
            if "学校类型" in content:
                print("✅ 页面包含学校类型字段")
            if "保存设置" in content:
                print("✅ 页面包含保存按钮")
                
        else:
            print(f"❌ 学校信息页面访问失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 前端页面访问测试异常: {e}")

def main():
    """主测试函数"""
    print("V1学校信息功能测试")
    print("=" * 50)
    
    # 1. 登录
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌，终止测试")
        return
    
    # 2. 获取当前学校信息
    current_info = test_get_school_info(token)
    
    # 3. 测试更新学校信息
    update_success = test_update_school_info(token)
    
    # 4. 测试学校类型持久化
    if update_success:
        test_school_level_persistence(token)
    
    # 5. 测试年级逻辑
    test_grade_logic_based_on_school_type(token)
    
    # 6. 测试前端页面访问
    test_frontend_access()
    
    print("\n" + "=" * 50)
    print("V1学校信息功能测试完成")
    
    # 恢复原始设置（如果有的话）
    if current_info and update_success:
        print("\n恢复原始学校信息...")
        try:
            headers = {"Authorization": f"Bearer {token}"}
            requests.put(f"{API_BASE}/school/info", json=current_info, headers=headers)
            print("✅ 原始学校信息已恢复")
        except:
            print("⚠️  恢复原始学校信息失败")

if __name__ == "__main__":
    main()