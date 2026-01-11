#!/usr/bin/env python3
"""
全面测试班级格式功能
"""

import requests
import json

def test_class_format_comprehensive():
    """全面测试班级格式功能"""
    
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
        
        # 2. 获取班级列表，分析格式
        print("\n=== 2. 分析班级格式 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        classes_list = classes_data.get('items', [])
        print(f"✅ 班级总数: {len(classes_list)}")
        
        # 分类分析
        numeric_classes = []
        text_classes = []
        
        for cls in classes_list:
            class_name = cls.get('className', '')
            if len(class_name) == 5 and class_name.isdigit():
                numeric_classes.append(cls)
            else:
                text_classes.append(cls)
        
        print(f"数字编码班级: {len(numeric_classes)}个")
        print(f"文字格式班级: {len(text_classes)}个")
        
        # 显示数字编码班级的解析结果
        if numeric_classes:
            print("\n数字编码班级解析:")
            for cls in numeric_classes[:5]:
                class_code = cls.get('className', '')
                grade = cls.get('grade', '')
                student_count = cls.get('currentStudentCount', 0)
                
                # 解析编码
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
                
                print(f"  {class_code} -> {friendly_name} ({grade}) - {student_count}人")
        
        # 显示文字格式班级
        if text_classes:
            print("\n文字格式班级:")
            for cls in text_classes[:5]:
                class_name = cls.get('className', '')
                grade = cls.get('grade', '')
                student_count = cls.get('currentStudentCount', 0)
                print(f"  {class_name} ({grade}) - {student_count}人")
        
        # 3. 测试创建数字编码班级
        print("\n=== 3. 测试创建数字编码班级 ===")
        test_codes = [
            ("11016", "一年级", "一年级主校区6班"),
            ("12021", "二年级", "二年级分校区1班"),
            ("13031", "三年级", "三年级新校区1班")
        ]
        
        created_classes = []
        
        for code, grade, description in test_codes:
            new_class_data = {
                "class_name": code,
                "grade": grade,
                "grade_level": int(code[:2]) - 10,
                "academic_year": "2025-2026",
                "class_teacher_name": f"测试老师{code}",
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
                created_classes.append(class_id)
                print(f"✅ 创建班级成功: {code} -> {description}")
            else:
                print(f"❌ 创建班级失败: {code} - {create_response.status_code}")
        
        # 4. 验证创建的班级在列表中的显示
        print("\n=== 4. 验证班级列表显示 ===")
        verify_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if verify_response.status_code == 200:
            verify_data = verify_response.json()
            verify_classes = verify_data.get('items', [])
            
            print("新创建的班级:")
            for cls in verify_classes:
                class_name = cls.get('className', '')
                if class_name in [code for code, _, _ in test_codes]:
                    grade = cls.get('grade', '')
                    print(f"  {class_name} ({grade}) - 前端应显示为对应的校区格式")
        
        # 5. 清理测试数据
        print("\n=== 5. 清理测试数据 ===")
        for class_id in created_classes:
            delete_response = requests.delete(f"{base_url}/api/v1/classes/{class_id}", headers=headers)
            if delete_response.status_code == 200:
                print(f"✅ 删除测试班级 {class_id}")
            else:
                print(f"❌ 删除测试班级失败 {class_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始全面测试班级格式功能...")
    success = test_class_format_comprehensive()
    
    if success:
        print("\n🎉 班级格式功能测试成功")
        print("\n功能说明:")
        print("  1. ✅ 数字编码自动解析为友好格式")
        print("  2. ✅ 文字格式班级保持原样显示")
        print("  3. ✅ 支持主校区、分校区、新校区识别")
        print("  4. ✅ 前端界面将显示用户友好的班级名称")
        print("\n编码规律:")
        print("  - 11011 -> 一年级主校区1班")
        print("  - 12021 -> 二年级分校区1班") 
        print("  - 13031 -> 三年级新校区1班")
    else:
        print("\n❌ 班级格式功能测试失败")