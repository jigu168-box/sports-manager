#!/usr/bin/env python3
"""
测试清除全部班级功能
"""

import requests
import json

def test_clear_all_classes():
    """测试清除全部班级功能"""
    
    base_url = "http://localhost:8002"
    
    try:
        # 1. 登录
        print("=== 1. 登录测试 ===")
        login_data = {"username": "admin", "password": "admin123"}
        login_response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        
        if login_response.status_code != 200:
            print(f"登录失败: {login_response.status_code}")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")
        
        # 2. 获取当前班级数量
        print("\n=== 2. 获取当前班级数量 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        initial_count = len(classes_data.get('items', []))
        print(f"✅ 当前班级数量: {initial_count}")
        
        if initial_count == 0:
            print("⚠️ 没有班级需要清除")
            return True
        
        # 3. 测试清除全部班级
        print("\n=== 3. 测试清除全部班级 ===")
        print("⚠️ 注意：这将删除所有班级数据！")
        
        # 为了安全，我们先创建一个测试班级，然后清除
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
            headers=headers
        )
        
        if create_response.status_code == 200:
            print("✅ 创建测试班级成功")
            
            # 现在测试清除功能
            clear_response = requests.delete(f"{base_url}/api/v1/classes/clear-all", headers=headers)
            
            if clear_response.status_code == 200:
                result = clear_response.json()
                print(f"✅ 清除班级成功: {result.get('message', 'N/A')}")
                print(f"删除数量: {result.get('deleted_count', 0)}")
                
                # 4. 验证清除结果
                print("\n=== 4. 验证清除结果 ===")
                verify_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
                
                if verify_response.status_code == 200:
                    verify_data = verify_response.json()
                    final_count = len(verify_data.get('items', []))
                    print(f"✅ 清除后班级数量: {final_count}")
                    
                    if final_count == 0:
                        print("🎉 所有班级已成功清除")
                        return True
                    else:
                        print(f"⚠️ 还有 {final_count} 个班级未清除")
                        return False
                else:
                    print(f"❌ 验证清除结果失败: {verify_response.status_code}")
                    return False
            else:
                print(f"❌ 清除班级失败: {clear_response.status_code}")
                print(f"错误信息: {clear_response.text}")
                return False
        else:
            print(f"❌ 创建测试班级失败: {create_response.status_code}")
            return False
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试清除全部班级功能...")
    print("⚠️ 警告：此测试将删除所有班级数据！")
    
    # 询问用户确认
    confirm = input("确定要继续吗？(输入 'yes' 确认): ")
    if confirm.lower() != 'yes':
        print("❌ 测试已取消")
        exit(0)
    
    success = test_clear_all_classes()
    
    if success:
        print("\n🎉 清除全部班级功能测试成功")
    else:
        print("\n❌ 清除全部班级功能测试失败")