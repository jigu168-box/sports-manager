#!/usr/bin/env python3
"""
测试学校类型保存修复
验证学校类型设置为初中后能正确保存和读取
"""

import requests
import json
import time

BASE_URL = "http://localhost:8001"

def test_school_level_persistence():
    """测试学校类型持久化"""
    session = requests.Session()
    
    print("🧪 测试学校类型保存修复")
    print("=" * 50)
    
    # 1. 管理员登录
    print("1. 管理员登录...")
    login_data = {"username": "admin", "password": "admin123"}
    response = session.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code}")
        return False
        
    token = response.json()["access_token"]
    session.headers.update({"Authorization": f"Bearer {token}"})
    print("✅ 登录成功")
    
    # 2. 获取当前学校信息
    print("\n2. 获取当前学校信息...")
    response = session.get(f"{BASE_URL}/api/v1/school/info")
    if response.status_code == 200:
        current_info = response.json()
        print(f"   当前学校类型: {current_info.get('schoolLevel', '未知')}")
    else:
        print(f"❌ 获取学校信息失败: {response.status_code}")
        return False
    
    # 3. 设置学校类型为初中
    print("\n3. 设置学校类型为初中...")
    update_data = {
        "schoolName": "测试初中",
        "schoolLevel": "middle",
        "principal": "张校长",
        "phone": "123-456-7890"
    }
    
    response = session.put(f"{BASE_URL}/api/v1/school/info", json=update_data)
    if response.status_code == 200:
        print("✅ 学校信息更新成功")
        print(f"   更新数据: {json.dumps(update_data, ensure_ascii=False)}")
    else:
        print(f"❌ 更新失败: {response.status_code}")
        print(f"   错误信息: {response.text}")
        return False
    
    # 4. 等待一下确保数据已保存
    time.sleep(1)
    
    # 5. 重新获取学校信息验证
    print("\n4. 验证学校类型是否正确保存...")
    response = session.get(f"{BASE_URL}/api/v1/school/info")
    if response.status_code == 200:
        updated_info = response.json()
        saved_level = updated_info.get('schoolLevel', '未知')
        saved_name = updated_info.get('schoolName', '未知')
        
        print(f"   保存后的学校名称: {saved_name}")
        print(f"   保存后的学校类型: {saved_level}")
        
        if saved_level == "middle":
            print("✅ 学校类型正确保存为 'middle'")
            success = True
        else:
            print(f"❌ 学校类型保存错误，期望 'middle'，实际 '{saved_level}'")
            success = False
    else:
        print(f"❌ 重新获取学校信息失败: {response.status_code}")
        success = False
    
    # 6. 测试其他学校类型
    print("\n5. 测试其他学校类型...")
    test_types = [
        ("primary", "小学"),
        ("high", "高中"), 
        ("combined", "九年一贯制"),
        ("complete", "完全中学")
    ]
    
    all_success = success
    
    for school_type, type_name in test_types:
        print(f"\n   测试 {type_name} ({school_type})...")
        
        # 更新学校类型
        update_data = {"schoolLevel": school_type}
        response = session.put(f"{BASE_URL}/api/v1/school/info", json=update_data)
        
        if response.status_code != 200:
            print(f"   ❌ 更新失败: {response.status_code}")
            all_success = False
            continue
            
        # 验证保存结果
        time.sleep(0.5)
        response = session.get(f"{BASE_URL}/api/v1/school/info")
        if response.status_code == 200:
            info = response.json()
            if info.get('schoolLevel') == school_type:
                print(f"   ✅ {type_name} 保存成功")
            else:
                print(f"   ❌ {type_name} 保存失败，期望 '{school_type}'，实际 '{info.get('schoolLevel')}'")
                all_success = False
        else:
            print(f"   ❌ 验证失败: {response.status_code}")
            all_success = False
    
    # 7. 恢复为初中进行最终验证
    print("\n6. 恢复为初中进行最终验证...")
    update_data = {"schoolLevel": "middle"}
    response = session.put(f"{BASE_URL}/api/v1/school/info", json=update_data)
    
    if response.status_code == 200:
        time.sleep(0.5)
        response = session.get(f"{BASE_URL}/api/v1/school/info")
        if response.status_code == 200:
            final_info = response.json()
            final_level = final_info.get('schoolLevel')
            if final_level == "middle":
                print("✅ 最终验证成功：学校类型正确保存为初中")
            else:
                print(f"❌ 最终验证失败：期望 'middle'，实际 '{final_level}'")
                all_success = False
        else:
            print("❌ 最终验证失败：无法获取学校信息")
            all_success = False
    else:
        print("❌ 最终验证失败：无法更新学校信息")
        all_success = False
    
    print("\n" + "=" * 50)
    if all_success:
        print("🎉 所有测试通过！学校类型保存功能正常工作")
        print("💡 现在可以在前端设置学校类型为初中，保存后不会变回小学")
    else:
        print("⚠️  部分测试失败，请检查后端实现")
    
    return all_success

if __name__ == "__main__":
    test_school_level_persistence()