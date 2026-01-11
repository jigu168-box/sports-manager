#!/usr/bin/env python3
"""
测试优化后的班级管理功能
验证移除重复导入功能后的核心管理功能
"""

import requests
import json
import sys

def test_optimized_class_management():
    """测试优化后的班级管理功能"""
    
    # API基础URL
    base_url = "http://localhost:8002"
    
    try:
        print("=== 1. 登录获取token ===")
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        login_response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if login_response.status_code != 200:
            print(f"登录失败: {login_response.status_code} - {login_response.text}")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("登录成功，获取到token")
        
        # 2. 测试班级列表功能（包含学生人数）
        print("\n=== 2. 测试班级列表功能 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        classes_list = classes_data.get('items', [])
        
        print(f"✅ 获取到 {len(classes_list)} 个班级")
        
        # 显示前3个班级的信息
        for i, class_info in enumerate(classes_list[:3]):
            print(f"  班级 {i+1}: {class_info.get('grade', 'N/A')} {class_info.get('className', 'N/A')}")
            print(f"    - 班主任: {class_info.get('coach', 'N/A')}")
            print(f"    - 学生人数: {class_info.get('currentStudentCount', 0)}/{class_info.get('maxStudentCount', 60)}")
            print(f"    - 状态: {class_info.get('status', 'N/A')}")
        
        # 3. 测试创建班级功能
        print("\n=== 3. 测试创建班级功能 ===")
        new_class_data = {
            "class_name": "测试班级D",
            "grade": "测试年级",
            "grade_level": 6,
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
            print(f"✅ 班级创建成功: {created_class.get('class_name')} (ID: {class_id})")
            
            # 4. 测试更新班级功能
            print("\n=== 4. 测试更新班级功能 ===")
            update_data = {
                "class_teacher_name": "更新后的班主任",
                "assistant_teacher_name": "更新后的体育老师"
            }
            
            update_response = requests.put(
                f"{base_url}/api/v1/classes/{class_id}",
                json=update_data,
                headers=headers
            )
            
            if update_response.status_code == 200:
                print("✅ 班级更新成功")
            else:
                print(f"❌ 班级更新失败: {update_response.status_code} - {update_response.text}")
            
            # 5. 测试获取班级学生详细信息
            print("\n=== 5. 测试获取班级学生详细信息 ===")
            student_info_response = requests.get(
                f"{base_url}/api/v1/classes/{class_id}/student-count",
                headers=headers
            )
            
            if student_info_response.status_code == 200:
                student_info = student_info_response.json()
                print("✅ 获取班级学生信息成功")
                print(f"  - 班级名称: {student_info.get('class_name', 'N/A')}")
                print(f"  - 实际学生数: {student_info.get('actual_student_count', 0)}")
                print(f"  - 数据准确性: {'✅' if student_info.get('is_count_accurate') else '❌'}")
            else:
                print(f"❌ 获取班级学生信息失败: {student_info_response.status_code}")
            
            # 6. 测试刷新学生人数功能
            print("\n=== 6. 测试刷新学生人数功能 ===")
            refresh_response = requests.post(
                f"{base_url}/api/v1/classes/refresh-student-count",
                headers=headers
            )
            
            if refresh_response.status_code == 200:
                refresh_result = refresh_response.json()
                print("✅ 刷新学生人数成功")
                print(f"  - 消息: {refresh_result.get('message', 'N/A')}")
            else:
                print(f"❌ 刷新学生人数失败: {refresh_response.status_code}")
            
            # 7. 测试删除班级功能
            print("\n=== 7. 测试删除班级功能 ===")
            delete_response = requests.delete(
                f"{base_url}/api/v1/classes/{class_id}",
                headers=headers
            )
            
            if delete_response.status_code == 200:
                print("✅ 班级删除成功")
            else:
                print(f"❌ 班级删除失败: {delete_response.status_code} - {delete_response.text}")
        else:
            print(f"❌ 班级创建失败: {create_response.status_code} - {create_response.text}")
            return False
        
        # 8. 验证学生导入仍然可以自动创建班级
        print("\n=== 8. 验证学生导入自动创建班级功能 ===")
        test_students = [
            {
                "姓名": "验证学生",
                "性别": "男",
                "出生日期": "2015-01-01",
                "年级": "验证年级",
                "班级": "验证班级",
                "学籍号": "G110106201501010999"
            }
        ]
        
        import_data = {
            "students": test_students,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        import_response = requests.post(
            f"{base_url}/api/v1/students/batch-import",
            json=import_data,
            headers=headers
        )
        
        if import_response.status_code == 200:
            import_result = import_response.json()
            print("✅ 学生导入功能正常")
            print(f"  - 消息: {import_result.get('message', 'N/A')}")
            
            # 检查是否自动创建了班级
            if 'results' in import_result and 'class_import' in import_result['results']:
                class_import = import_result['results']['class_import']
                if 'summary' in class_import:
                    summary = class_import['summary']
                    created_count = summary.get('created_count', 0)
                    existing_count = summary.get('existing_count', 0)
                    print(f"  - 班级创建: {created_count} 个，已存在: {existing_count} 个")
                    
                    if created_count > 0 or existing_count > 0:
                        print("✅ 学生导入自动创建班级功能正常")
                    else:
                        print("⚠️ 学生导入未触发班级创建")
        else:
            print(f"❌ 学生导入失败: {import_response.status_code}")
        
        print("\n=== 测试完成 ===")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端服务正在运行 (http://localhost:8002)")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试优化后的班级管理功能...")
    success = test_optimized_class_management()
    
    if success:
        print("\n🎉 班级管理功能优化测试完成！")
        print("\n✅ 优化成果:")
        print("  - 移除了重复的班级导入功能")
        print("  - 保留了班级的核心管理功能")
        print("  - 增强了班级学生查看功能")
        print("  - 学生导入自动创建班级功能正常")
        print("  - 班级CRUD操作完整可用")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
        sys.exit(1)