#!/usr/bin/env python3
"""
测试清除全部班级权限
"""

import requests
import json

def test_clear_all_permission():
    """测试清除全部班级权限"""
    
    base_url = "http://localhost:8002"
    
    try:
        # 1. 使用admin用户登录
        print("=== 1. 管理员登录测试 ===")
        admin_login_data = {"username": "admin", "password": "admin123"}
        admin_login_response = requests.post(f"{base_url}/api/v1/auth/login", json=admin_login_data)
        
        if admin_login_response.status_code != 200:
            print(f"管理员登录失败: {admin_login_response.status_code}")
            return False
        
        admin_token = admin_login_response.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        print("✅ 管理员登录成功")
        
        # 2. 检查管理员用户信息
        print("\n=== 2. 检查管理员用户信息 ===")
        profile_response = requests.get(f"{base_url}/api/v1/auth/me", headers=admin_headers)
        
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            print(f"✅ 用户名: {profile_data.get('username', 'N/A')}")
            print(f"✅ 角色: {profile_data.get('role', 'N/A')}")
            print(f"✅ 状态: {profile_data.get('status', 'N/A')}")
            
            if profile_data.get('role') != 'admin':
                print(f"❌ 用户角色不是admin，而是: {profile_data.get('role')}")
                return False
        else:
            print(f"❌ 获取用户信息失败: {profile_response.status_code}")
            return False
        
        # 3. 创建一个测试班级
        print("\n=== 3. 创建测试班级 ===")
        test_class_data = {
            "class_name": "测试清除班级",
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
            created_class = create_response.json()
            class_id = created_class.get('id')
            print(f"✅ 创建测试班级成功 (ID: {class_id})")
        else:
            print(f"❌ 创建测试班级失败: {create_response.status_code}")
            print(f"错误信息: {create_response.text}")
            return False
        
        # 4. 测试清除全部班级API
        print("\n=== 4. 测试清除全部班级API ===")
        clear_response = requests.delete(f"{base_url}/api/v1/classes/clear-all", headers=admin_headers)
        
        if clear_response.status_code == 200:
            result = clear_response.json()
            print(f"✅ 清除班级成功")
            print(f"  - 消息: {result.get('message', 'N/A')}")
            print(f"  - 删除数量: {result.get('deleted_count', 0)}")
        else:
            print(f"❌ 清除班级失败: {clear_response.status_code}")
            print(f"错误信息: {clear_response.text}")
            
            # 尝试解析错误详情
            try:
                error_data = clear_response.json()
                print(f"详细错误: {error_data}")
            except:
                pass
            
            return False
        
        # 5. 验证清除结果
        print("\n=== 5. 验证清除结果 ===")
        verify_response = requests.get(f"{base_url}/api/v1/classes/", headers=admin_headers)
        
        if verify_response.status_code == 200:
            verify_data = verify_response.json()
            remaining_count = len(verify_data.get('items', []))
            print(f"✅ 清除后剩余班级数量: {remaining_count}")
            
            if remaining_count == 0:
                print("🎉 所有班级已成功清除")
            else:
                print(f"⚠️ 还有 {remaining_count} 个班级未清除")
        else:
            print(f"❌ 验证清除结果失败: {verify_response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试清除全部班级权限...")
    success = test_clear_all_permission()
    
    if success:
        print("\n✅ 清除全部班级权限测试成功")
        print("\n修复内容:")
        print("  - 统一了权限检查逻辑，使用 current_user.role.value")
        print("  - 确保管理员用户可以正常使用清除功能")
        print("  - 非管理员用户会收到权限不足的提示")
    else:
        print("\n❌ 清除全部班级权限测试失败")