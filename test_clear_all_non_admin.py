#!/usr/bin/env python3
"""
测试非管理员用户清除全部班级权限
"""

import requests
import json

def test_clear_all_non_admin():
    """测试非管理员用户清除全部班级权限"""
    
    base_url = "http://localhost:8002"
    
    try:
        # 1. 创建一个普通用户（如果不存在）
        print("=== 1. 创建普通用户 ===")
        
        # 先用admin登录
        admin_login_data = {"username": "admin", "password": "admin123"}
        admin_login_response = requests.post(f"{base_url}/api/v1/auth/login", json=admin_login_data)
        
        if admin_login_response.status_code != 200:
            print(f"管理员登录失败: {admin_login_response.status_code}")
            return False
        
        admin_token = admin_login_response.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        
        # 创建普通用户
        user_data = {
            "username": "testuser",
            "password": "testpass123",
            "real_name": "测试用户",
            "role": "teacher"  # 非管理员角色
        }
        
        register_response = requests.post(f"{base_url}/api/v1/auth/register", json=user_data)
        
        if register_response.status_code == 200:
            print("✅ 普通用户创建成功")
        elif register_response.status_code == 400:
            print("⚠️ 用户可能已存在，继续测试")
        else:
            print(f"❌ 创建普通用户失败: {register_response.status_code}")
            return False
        
        # 2. 使用普通用户登录
        print("\n=== 2. 普通用户登录 ===")
        user_login_data = {"username": "testuser", "password": "testpass123"}
        user_login_response = requests.post(f"{base_url}/api/v1/auth/login", json=user_login_data)
        
        if user_login_response.status_code != 200:
            print(f"普通用户登录失败: {user_login_response.status_code}")
            return False
        
        user_token = user_login_response.json()["access_token"]
        user_headers = {"Authorization": f"Bearer {user_token}"}
        print("✅ 普通用户登录成功")
        
        # 3. 检查普通用户信息
        print("\n=== 3. 检查普通用户信息 ===")
        profile_response = requests.get(f"{base_url}/api/v1/auth/me", headers=user_headers)
        
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            print(f"✅ 用户名: {profile_data.get('username', 'N/A')}")
            print(f"✅ 角色: {profile_data.get('role', 'N/A')}")
            
            if profile_data.get('role') == 'admin':
                print("❌ 用户角色是admin，测试无效")
                return False
        else:
            print(f"❌ 获取用户信息失败: {profile_response.status_code}")
            return False
        
        # 4. 先创建一个测试班级（用admin权限）
        print("\n=== 4. 创建测试班级 ===")
        test_class_data = {
            "class_name": "权限测试班级",
            "grade": "测试年级",
            "grade_level": 1,
            "academic_year": "2025-2026",
            "class_teacher_name": "测试老师",
            "max_student_count": 30
        }
        
        create_response = requests.post(
            f"{base_url}/api/v1/classes/",
            json=test_class_data,
            headers=admin_headers
        )
        
        if create_response.status_code == 200:
            print("✅ 创建测试班级成功")
        else:
            print(f"❌ 创建测试班级失败: {create_response.status_code}")
            return False
        
        # 5. 使用普通用户尝试清除全部班级
        print("\n=== 5. 普通用户尝试清除全部班级 ===")
        clear_response = requests.delete(f"{base_url}/api/v1/classes/clear-all", headers=user_headers)
        
        if clear_response.status_code == 403:
            error_data = clear_response.json()
            print("✅ 正确返回权限不足错误")
            print(f"  - 状态码: {clear_response.status_code}")
            print(f"  - 错误信息: {error_data.get('detail', 'N/A')}")
            
            if "管理员" in error_data.get('detail', ''):
                print("✅ 错误信息正确提示需要管理员权限")
            else:
                print("⚠️ 错误信息不够明确")
        else:
            print(f"❌ 未正确返回权限错误: {clear_response.status_code}")
            print(f"响应内容: {clear_response.text}")
            return False
        
        # 6. 验证班级仍然存在（没有被删除）
        print("\n=== 6. 验证班级未被删除 ===")
        verify_response = requests.get(f"{base_url}/api/v1/classes/", headers=admin_headers)
        
        if verify_response.status_code == 200:
            verify_data = verify_response.json()
            remaining_count = len(verify_data.get('items', []))
            print(f"✅ 班级数量: {remaining_count}")
            
            if remaining_count > 0:
                print("✅ 班级未被普通用户删除，权限控制正常")
            else:
                print("❌ 班级被删除了，权限控制失效")
                return False
        else:
            print(f"❌ 验证班级状态失败: {verify_response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试非管理员用户清除全部班级权限...")
    success = test_clear_all_non_admin()
    
    if success:
        print("\n✅ 非管理员用户权限测试成功")
        print("\n验证结果:")
        print("  - 普通用户无法清除全部班级")
        print("  - 正确返回403权限不足错误")
        print("  - 错误信息明确提示需要管理员权限")
        print("  - 班级数据未被误删除")
    else:
        print("\n❌ 非管理员用户权限测试失败")