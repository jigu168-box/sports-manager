#!/usr/bin/env python3
"""
测试智能导入年级显示修复
模拟实际的学生导入场景
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
import json

def test_smart_import_with_grade_fix():
    """测试智能导入年级修复"""
    print("=== 测试智能导入年级修复 ===")
    
    # 测试数据 - 模拟从Excel导入的学生数据
    test_students = [
        {
            "student_id": "2024001",
            "name": "张三",
            "grade": "11",  # 编码格式
            "class_name": "11011",
            "gender": "男"
        },
        {
            "student_id": "2024002", 
            "name": "李四",
            "grade": "1",   # 数字格式
            "class_name": "一年级1班",
            "gender": "女"
        },
        {
            "student_id": "2024003",
            "name": "王五", 
            "grade": "一年级",  # 中文格式
            "class_name": "一年级2班",
            "gender": "男"
        }
    ]
    
    try:
        # 测试班级自动导入API
        url = "http://localhost:8000/api/v1/classes/auto-import"
        
        # 准备请求数据
        payload = {
            "students_data": test_students
        }
        
        # 获取访问令牌
        token = get_access_token()
        if not token:
            print("❌ 无法获取访问令牌，请确保系统正在运行")
            return
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        print("发送智能导入请求...")
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 智能导入成功!")
            print(f"创建的班级: {len(result.get('created', []))}")
            print(f"已存在的班级: {len(result.get('existing', []))}")
            print(f"失败的班级: {len(result.get('failed', []))}")
            
            # 检查创建的班级年级显示
            print("\n创建的班级详情:")
            for cls in result.get('created', []):
                print(f"- ID: {cls['id']}, 年级: {cls['grade']}, 班级: {cls['class_name']}")
            
            print("\n已存在的班级详情:")
            for cls in result.get('existing', []):
                print(f"- ID: {cls['id']}, 年级: {cls['grade']}, 班级: {cls['class_name']}")
                
        else:
            print(f"❌ 智能导入失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务正在运行")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

def get_access_token():
    """获取访问令牌"""
    try:
        # 尝试使用管理员账户登录
        login_url = "http://localhost:8000/api/v1/auth/login"
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        response = requests.post(login_url, data=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        else:
            print(f"登录失败: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"获取令牌失败: {str(e)}")
        return None

def test_class_list_display():
    """测试班级列表显示"""
    print("\n=== 测试班级列表显示 ===")
    
    try:
        token = get_access_token()
        if not token:
            print("❌ 无法获取访问令牌")
            return
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        # 获取班级列表
        url = "http://localhost:8000/api/v1/classes/"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            classes = result.get('items', [])
            
            print(f"✅ 获取到 {len(classes)} 个班级")
            print("\n班级年级显示检查:")
            
            for cls in classes:
                grade = cls.get('grade', '未知')
                class_name = cls.get('class_name', '未知')
                print(f"- 班级ID: {cls.get('id')}, 年级: {grade}, 班级名: {class_name}")
                
                # 检查年级是否为编码格式
                if grade.isdigit() and len(grade) == 2:
                    print(f"  ⚠️  年级显示为编码格式: {grade}")
                elif "年级" in grade:
                    print(f"  ✅ 年级显示正常: {grade}")
                    
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

if __name__ == "__main__":
    test_smart_import_with_grade_fix()
    test_class_list_display()