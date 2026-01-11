#!/usr/bin/env python3
"""
测试班级格式显示
"""

import requests
import json

def test_class_format_display():
    """测试班级格式显示"""
    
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
        
        # 2. 获取班级列表，检查编码格式
        print("\n=== 2. 获取班级列表 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        print(f"✅ 班级数量: {len(classes_data.get('items', []))}")
        
        # 显示前10个班级的编码格式
        print("\n班级编码格式:")
        for i, cls in enumerate(classes_data.get('items', [])[:10]):
            class_code = cls.get('className', '')
            grade = cls.get('grade', '')
            student_count = cls.get('currentStudentCount', 0)
            
            # 解析编码
            if len(class_code) == 5:
                grade_code = class_code[:2]
                school_code = class_code[2:4]
                class_number = class_code[4:]
                
                school_map = {
                    '01': '主校区',
                    '02': '分校区', 
                    '03': '新校区'
                }
                school_name = school_map.get(school_code, f'校区{school_code}')
                friendly_name = f"{school_name}{class_number}班"
                
                print(f"  {i+1}. {class_code} -> {friendly_name} ({grade}) - {student_count}人")
            else:
                print(f"  {i+1}. {class_code} (格式异常)")
        
        # 3. 测试创建新班级（使用编码格式）
        print("\n=== 3. 测试创建班级 ===")
        new_class_data = {
            "class_name": "11015",  # 一年级主校区5班
            "grade": "一年级",
            "grade_level": 1,
            "academic_year": "2025-2026",
            "class_teacher_name": "测试老师",
            "assistant_teacher_name": "测试体育老师",
            "max_student_count": 50
        }
        
        create_response = requests.post(
            f"{base_url}/api/v1/classes/",
            json=new_class_data,
            headers=headers
        )
        
        if create_response.status_code == 200:
            created_class = create_response.json()
            class_id = created_class.get('id')
            print(f"✅ 创建班级成功")
            print(f"  班级编码: {created_class.get('class_name', 'N/A')}")
            print(f"  年级: {created_class.get('grade', 'N/A')}")
            
            # 4. 删除测试班级
            print("\n=== 4. 删除测试班级 ===")
            delete_response = requests.delete(f"{base_url}/api/v1/classes/{class_id}", headers=headers)
            
            if delete_response.status_code == 200:
                print("✅ 删除测试班级成功")
            else:
                print(f"❌ 删除测试班级失败: {delete_response.status_code}")
        else:
            print(f"❌ 创建班级失败: {create_response.status_code}")
            print(f"错误信息: {create_response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试班级格式显示...")
    success = test_class_format_display()
    
    if success:
        print("\n✅ 班级格式显示测试成功")
        print("\n编码规律:")
        print("  - 前2位: 年级码 (11=一年级, 12=二年级, 13=三年级等)")
        print("  - 中2位: 校区码 (01=主校区, 02=分校区, 03=新校区)")
        print("  - 后1位: 班级号 (1, 2, 3, 4等)")
        print("  - 示例: 11011 = 一年级主校区1班")
    else:
        print("\n❌ 班级格式显示测试失败")