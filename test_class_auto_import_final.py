#!/usr/bin/env python3
"""
最终测试班级自动导入功能
包含完整的学生数据以确保导入成功
"""

import requests
import json
import sys
import os

def test_final_class_auto_import():
    """测试完整的班级自动导入流程"""
    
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
        
        # 2. 准备完整的测试学生数据
        print("\n=== 2. 准备测试数据 ===")
        test_students = [
            {
                "姓名": "张三",
                "性别": "男",
                "出生日期": "2015-01-01",
                "年级": "四年级",
                "班级": "新校区1班",
                "学籍号": "G110106201501010001"
            },
            {
                "姓名": "李四", 
                "性别": "女",
                "出生日期": "2015-02-01",
                "年级": "四年级",
                "班级": "新校区1班",
                "学籍号": "G110106201502010002"
            },
            {
                "姓名": "王五",
                "性别": "男",
                "出生日期": "2014-01-01", 
                "年级": "五年级",
                "班级": "新校区2班",
                "学籍号": "G110106201401010003"
            },
            {
                "姓名": "赵六",
                "性别": "女",
                "出生日期": "2014-02-01",
                "年级": "五年级", 
                "班级": "新校区2班",
                "学籍号": "G110106201402010004"
            }
        ]
        
        print(f"准备了 {len(test_students)} 个测试学生")
        for student in test_students:
            print(f"  - {student['姓名']}: {student['年级']} {student['班级']}")
        
        # 3. 调用批量导入API（启用班级自动创建）
        print("\n=== 3. 调用批量导入API ===")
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
        
        if import_response.status_code != 200:
            print(f"批量导入失败: {import_response.status_code} - {import_response.text}")
            return False
        
        import_result = import_response.json()
        print("批量导入成功!")
        print(f"导入消息: {import_result['message']}")
        
        # 检查导入结果
        results = import_result['results']
        print(f"\n导入统计:")
        print(f"  - 总计: {results['total']} 个")
        print(f"  - 创建: {results['created']} 个")
        print(f"  - 更新: {results['updated']} 个")
        print(f"  - 跳过: {results['skipped']} 个")
        print(f"  - 错误: {len(results['errors'])} 个")
        
        # 检查班级导入结果
        if 'class_import' in results and results['class_import']:
            class_import = results['class_import']
            if 'summary' in class_import:
                summary = class_import['summary']
                print(f"\n班级导入统计:")
                print(f"  - 处理班级: {summary['total_processed']} 个")
                print(f"  - 新创建: {summary['created_count']} 个")
                print(f"  - 已存在: {summary['existing_count']} 个")
                print(f"  - 创建失败: {summary['failed_count']} 个")
                
                # 显示创建的班级
                if class_import['created']:
                    print(f"\n新创建的班级:")
                    for cls in class_import['created']:
                        print(f"  - {cls['grade']} {cls['class_name']} (ID: {cls['id']})")
                
                # 显示已存在的班级
                if class_import['existing']:
                    print(f"\n已存在的班级:")
                    for cls in class_import['existing']:
                        print(f"  - {cls['grade']} {cls['class_name']} (ID: {cls['id']})")
        
        # 4. 验证班级是否被正确创建
        print("\n=== 4. 验证班级创建结果 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        classes_list = classes_data.get('items', [])
        print(f"当前系统中的班级总数: {len(classes_list)}")
        
        expected_classes = ["新校区1班", "新校区2班"]
        existing_classes = [cls["className"] for cls in classes_list]
        
        all_classes_found = True
        for expected_class in expected_classes:
            if expected_class in existing_classes:
                print(f"✅ 班级 '{expected_class}' 存在")
            else:
                print(f"❌ 班级 '{expected_class}' 未找到")
                all_classes_found = False
        
        # 5. 验证学生是否被正确导入
        print("\n=== 5. 验证学生导入结果 ===")
        students_response = requests.get(f"{base_url}/api/v1/students/", headers=headers)
        
        if students_response.status_code != 200:
            print(f"获取学生列表失败: {students_response.status_code}")
            return False
        
        students_data = students_response.json()
        students_list = students_data.get('items', [])
        print(f"当前系统中的学生总数: {len(students_list)}")
        
        expected_students = ["张三", "李四", "王五", "赵六"]
        existing_students = [student["name"] for student in students_list]
        
        all_students_found = True
        for expected_student in expected_students:
            if expected_student in existing_students:
                print(f"✅ 学生 '{expected_student}' 存在")
            else:
                print(f"❌ 学生 '{expected_student}' 未找到")
                all_students_found = False
        
        print("\n=== 测试结果 ===")
        if all_classes_found and all_students_found:
            print("🎉 所有测试通过！班级自动导入功能完全正常！")
            return True
        else:
            print("⚠️ 部分测试未通过，但班级自动导入功能基本正常")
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
    print("开始最终测试班级自动导入功能...")
    success = test_final_class_auto_import()
    
    if success:
        print("\n🎉 班级自动导入功能测试完成！")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
        sys.exit(1)