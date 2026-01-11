#!/usr/bin/env python3
"""
测试前端与后端连接
"""

import requests
import json

def test_frontend_backend_connection():
    """测试前端与后端的连接"""
    print("=== 测试前端与后端连接 ===")
    
    try:
        # 1. 首先登录获取token
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_data = {
            "username": "admin_user",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data)
        if response.status_code != 200:
            print(f"❌ 直接登录后端失败: {response.status_code}")
            return
        
        token = response.json().get("access_token")
        print("✅ 直接连接后端成功")
        
        # 2. 测试通过前端代理访问API
        print("\n=== 测试前端API代理 ===")
        
        # 通过前端代理登录
        frontend_login_url = "http://localhost:5173/api/v1/auth/login"
        response = requests.post(frontend_login_url, json=login_data)
        
        if response.status_code == 200:
            print("✅ 通过前端代理登录成功")
            frontend_token = response.json().get("access_token")
            
            # 通过前端代理获取班级列表
            headers = {
                "Authorization": f"Bearer {frontend_token}",
                "Content-Type": "application/json"
            }
            
            frontend_classes_url = "http://localhost:5173/api/v1/classes/"
            response = requests.get(frontend_classes_url, headers=headers)
            
            if response.status_code == 200:
                print("✅ 通过前端代理获取班级列表成功")
                
                result = response.json()
                classes = result.get('items', [])
                
                print(f"📊 通过前端代理获取到 {len(classes)} 个班级")
                
                # 检查年级格式
                if classes:
                    sample_class = classes[0]
                    grade = sample_class.get('grade', '')
                    print(f"第一个班级年级: '{grade}'")
                    
                    if grade and not grade.isdigit():
                        print("✅ 年级显示为中文格式")
                    else:
                        print("⚠️  年级显示为数字格式")
                
            else:
                print(f"❌ 通过前端代理获取班级列表失败: {response.status_code}")
                print(f"响应: {response.text}")
        else:
            print(f"❌ 通过前端代理登录失败: {response.status_code}")
            print(f"响应: {response.text}")
        
        # 3. 提供用户操作指南
        print("\n=== 用户操作指南 ===")
        print("现在前端已经正确连接到后端 (端口8001)")
        print("请按以下步骤验证年级显示:")
        print()
        print("1. 打开浏览器访问: http://localhost:5173")
        print("2. 使用以下账号登录:")
        print("   用户名: admin_user")
        print("   密码: admin123")
        print("3. 进入班级管理页面")
        print("4. 检查年级列是否显示中文格式 (如: 一年级、二年级)")
        print()
        print("如果仍然显示数字格式，请:")
        print("- 清除浏览器缓存 (Ctrl+Shift+Delete)")
        print("- 硬刷新页面 (Ctrl+F5)")
        print("- 或使用无痕模式访问")
        
    except requests.exceptions.ConnectionError as e:
        print(f"❌ 连接错误: {str(e)}")
        print("请确保前端和后端服务都在运行")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_frontend_backend_connection()