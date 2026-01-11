#!/usr/bin/env python3
"""
调试班级编辑422错误
"""

import requests
import json
from datetime import datetime

# API配置
BASE_URL = "http://localhost:8000"
API_V2_URL = f"{BASE_URL}/api/v2"

def debug_class_edit_error():
    """调试班级编辑422错误"""
    print("=== 班级编辑422错误调试 ===")
    
    # 1. 登录获取token
    print("\n1. 登录系统...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_V2_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✓ 登录成功")
        else:
            print(f"✗ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ 登录异常: {e}")
        return False
    
    # 2. 获取班级列表
    print("\n2. 获取班级列表...")
    try:
        response = requests.get(f"{API_V2_URL}/academic/classes", headers=headers)
        if response.status_code == 200:
            classes_data = response.json()
            classes = classes_data.get("items", [])
            print(f"✓ 获取到 {len(classes)} 个班级")
            
            if classes:
                # 显示第一个班级的字段结构
                first_class = classes[0]
                print(f"\n班级字段结构示例:")
                for key, value in first_class.items():
                    print(f"  {key}: {value}")
            else:
                print("! 没有班级数据")
                return False
        else:
            print(f"✗ 获取班级列表失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ 获取班级列表异常: {e}")
        return False
    
    # 3. 测试班级更新 - 模拟前端提交的数据
    if classes:
        print("\n3. 测试班级更新...")
        test_class = classes[0]
        class_id = test_class["id"]
        
        # 模拟前端提交的数据结构
        update_data = {
            "class_code": test_class.get("class_code"),
            "class_name": test_class.get("class_name"),
            "grade": test_class.get("grade"),
            "grade_level": int(test_class.get("grade", "1")),
            "academic_year": test_class.get("academic_year"),
            "class_teacher_name": test_class.get("class_teacher_name"),
            "assistant_teacher_name": test_class.get("assistant_teacher_name"),
            "classroom": test_class.get("classroom"),
            "max_student_count": test_class.get("max_student_count"),
            "status": test_class.get("status"),
            "description": test_class.get("description")
        }
        
        # 移除None值
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        print(f"更新数据: {json.dumps(update_data, ensure_ascii=False, indent=2)}")
        
        try:
            response = requests.put(
                f"{API_V2_URL}/academic/classes/{class_id}",
                json=update_data,
                headers=headers
            )
            
            if response.status_code == 200:
                updated_class = response.json()
                print("✓ 班级更新成功")
            else:
                print(f"✗ 班级更新失败: {response.status_code}")
                print(f"错误详情: {response.text}")
                
                # 分析422错误
                if response.status_code == 422:
                    try:
                        error_detail = response.json()
                        print("422错误详细信息:")
                        print(json.dumps(error_detail, ensure_ascii=False, indent=2))
                    except:
                        print("无法解析错误详情")
                
                return False
                
        except Exception as e:
            print(f"✗ 班级更新异常: {e}")
            return False
    
    return True

if __name__ == "__main__":
    success = debug_class_edit_error()
    if not success:
        print("\n❌ 调试发现问题，需要修复API或数据结构。")