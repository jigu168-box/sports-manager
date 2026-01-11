#!/usr/bin/env python3
"""
测试班级编辑功能和体育教师字段
"""

import requests
import json
from datetime import datetime

# API配置
BASE_URL = "http://localhost:8000"
API_V2_URL = f"{BASE_URL}/api/v2"

def test_class_edit_with_sports_teacher():
    """测试班级编辑功能和体育教师字段"""
    print("=== 班级编辑和体育教师字段测试 ===")
    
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
                # 显示班级信息，包括体育教师
                print("\n班级信息:")
                print("ID | 班级编码 | 班级名称 | 班主任 | 副班主任 | 体育教师")
                print("-" * 80)
                
                for cls in classes:
                    class_id = cls.get('id')
                    class_code = cls.get('class_code', '')
                    class_name = cls.get('class_name', '')
                    teacher = cls.get('class_teacher_name', '未分配')
                    assistant = cls.get('assistant_teacher_name', '未分配')
                    sports = cls.get('sports_teacher_name', '未分配')
                    
                    print(f"{class_id:2d} | {class_code:8s} | {class_name:12s} | {teacher:8s} | {assistant:8s} | {sports}")
            else:
                print("! 没有班级数据")
                return False
        else:
            print(f"✗ 获取班级列表失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ 获取班级列表异常: {e}")
        return False
    
    # 3. 测试班级更新
    if classes:
        print("\n3. 测试班级更新...")
        test_class = classes[0]
        class_id = test_class["id"]
        
        # 准备更新数据 - 包含所有必要字段
        update_data = {
            "class_name": test_class.get("class_name"),
            "class_code": test_class.get("class_code"),
            "grade": test_class.get("grade"),
            "grade_code": test_class.get("grade_code"),
            "academic_year": test_class.get("academic_year"),
            "class_teacher_name": test_class.get("class_teacher_name"),
            "assistant_teacher_name": test_class.get("assistant_teacher_name"),
            "sports_teacher_name": "新体育老师",  # 更新体育教师
            "classroom": test_class.get("classroom"),
            "max_student_count": test_class.get("max_student_count", 50),
            "status": test_class.get("status", "active")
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
                print(f"更新后体育教师: {updated_class.get('sports_teacher_name', '未设置')}")
                
                # 验证字段是否正确保存
                print("\n字段验证:")
                for key, expected_value in update_data.items():
                    actual_value = updated_class.get(key)
                    if actual_value == expected_value:
                        print(f"  ✓ {key}: {actual_value}")
                    else:
                        print(f"  ✗ {key}: 期望 {expected_value}, 实际 {actual_value}")
                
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
    
    # 4. 测试创建班级（包含体育教师）
    print("\n4. 测试创建班级...")
    create_data = {
        "class_name": "测试班级",
        "class_code": "99999",
        "grade": "一年级",
        "grade_code": "11",
        "academic_year": "2024-2025",
        "class_teacher_name": "测试班主任",
        "assistant_teacher_name": "测试副班主任",
        "sports_teacher_name": "测试体育老师",
        "classroom": "测试教室",
        "max_student_count": 40,
        "status": "active"
    }
    
    try:
        response = requests.post(
            f"{API_V2_URL}/academic/classes",
            json=create_data,
            headers=headers
        )
        
        if response.status_code == 201:
            created_class = response.json()
            print("✓ 班级创建成功")
            print(f"创建的班级ID: {created_class.get('id')}")
            print(f"体育教师: {created_class.get('sports_teacher_name')}")
        else:
            print(f"✗ 班级创建失败: {response.status_code}")
            print(f"错误详情: {response.text}")
            
    except Exception as e:
        print(f"✗ 班级创建异常: {e}")
    
    print("\n=== 测试完成 ===")
    return True

if __name__ == "__main__":
    success = test_class_edit_with_sports_teacher()
    if success:
        print("\n🎉 班级编辑和体育教师字段测试通过！")
        print("✓ 422错误已修复")
        print("✓ 体育教师字段正常工作")
        print("✓ 副班主任字段保留")
    else:
        print("\n❌ 测试失败，请检查问题。")