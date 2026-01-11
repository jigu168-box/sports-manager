#!/usr/bin/env python3
"""
测试学生人数功能
验证班级学生人数的计算和显示
"""

import requests
import json
import sys
import os

def test_student_count_feature():
    """测试学生人数功能"""
    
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
        
        # 2. 获取班级列表，检查学生人数字段
        print("\n=== 2. 获取班级列表 ===")
        classes_response = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response.status_code != 200:
            print(f"获取班级列表失败: {classes_response.status_code}")
            return False
        
        classes_data = classes_response.json()
        classes_list = classes_data.get('items', [])
        
        print(f"获取到 {len(classes_list)} 个班级")
        
        # 检查每个班级的学生人数信息
        for i, class_info in enumerate(classes_list[:3]):  # 只显示前3个班级
            print(f"\n班级 {i+1}:")
            print(f"  - 班级名称: {class_info.get('className', 'N/A')}")
            print(f"  - 年级: {class_info.get('grade', 'N/A')}")
            print(f"  - 最大学生数: {class_info.get('maxStudentCount', 'N/A')}")
            print(f"  - 当前学生数: {class_info.get('currentStudentCount', 'N/A')}")
            
            # 测试获取详细学生人数信息
            if 'id' in class_info:
                class_id = class_info['id']
                detail_response = requests.get(
                    f"{base_url}/api/v1/classes/{class_id}/student-count", 
                    headers=headers
                )
                
                if detail_response.status_code == 200:
                    detail_info = detail_response.json()
                    print(f"  - 实际学生数: {detail_info.get('actual_student_count', 'N/A')}")
                    print(f"  - 数据准确性: {'✅' if detail_info.get('is_count_accurate') else '❌'}")
                    
                    students = detail_info.get('students', [])
                    if students:
                        print(f"  - 学生列表 (前3个):")
                        for j, student in enumerate(students[:3]):
                            print(f"    {j+1}. {student.get('name', 'N/A')} ({student.get('student_no', 'N/A')})")
                else:
                    print(f"  - 获取详细信息失败: {detail_response.status_code}")
        
        # 3. 测试刷新所有班级学生人数
        print("\n=== 3. 测试刷新班级学生人数 ===")
        refresh_response = requests.post(
            f"{base_url}/api/v1/classes/refresh-student-count",
            headers=headers
        )
        
        if refresh_response.status_code == 200:
            refresh_result = refresh_response.json()
            print("✅ 刷新成功:")
            print(f"  - 消息: {refresh_result.get('message', 'N/A')}")
            result = refresh_result.get('result', {})
            print(f"  - 总班级数: {result.get('total_classes', 'N/A')}")
            print(f"  - 更新成功: {result.get('updated_count', 'N/A')}")
            print(f"  - 更新失败: {result.get('failed_count', 'N/A')}")
        else:
            print(f"❌ 刷新失败: {refresh_response.status_code} - {refresh_response.text}")
        
        # 4. 再次获取班级列表，验证数据更新
        print("\n=== 4. 验证数据更新 ===")
        classes_response2 = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
        
        if classes_response2.status_code == 200:
            classes_data2 = classes_response2.json()
            classes_list2 = classes_data2.get('items', [])
            
            print("更新后的班级学生人数:")
            for i, class_info in enumerate(classes_list2[:3]):
                print(f"  班级 {i+1}: {class_info.get('className', 'N/A')} - "
                      f"{class_info.get('currentStudentCount', 0)}/{class_info.get('maxStudentCount', 60)}")
        
        # 5. 测试导入学生并验证人数更新
        print("\n=== 5. 测试导入学生并验证人数更新 ===")
        test_students = [
            {
                "姓名": "测试学生A",
                "性别": "男",
                "出生日期": "2015-01-01",
                "年级": "六年级",
                "班级": "测试班级A",
                "学籍号": "G110106201501010101"
            },
            {
                "姓名": "测试学生B",
                "性别": "女",
                "出生日期": "2015-02-01",
                "年级": "六年级",
                "班级": "测试班级A",
                "学籍号": "G110106201502010102"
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
            print("✅ 学生导入成功:")
            print(f"  - 消息: {import_result.get('message', 'N/A')}")
            
            # 检查是否创建了新班级
            if 'results' in import_result and 'class_import' in import_result['results']:
                class_import = import_result['results']['class_import']
                if 'summary' in class_import:
                    summary = class_import['summary']
                    print(f"  - 新创建班级: {summary.get('created_count', 0)} 个")
                    
                    # 如果创建了新班级，检查其学生人数
                    if summary.get('created_count', 0) > 0:
                        print("\n=== 6. 验证新班级的学生人数 ===")
                        # 重新获取班级列表
                        classes_response3 = requests.get(f"{base_url}/api/v1/classes/", headers=headers)
                        if classes_response3.status_code == 200:
                            classes_data3 = classes_response3.json()
                            classes_list3 = classes_data3.get('items', [])
                            
                            # 查找测试班级
                            test_class = None
                            for cls in classes_list3:
                                if cls.get('className') == '测试班级A':
                                    test_class = cls
                                    break
                            
                            if test_class:
                                print(f"找到测试班级: {test_class.get('className')}")
                                print(f"  - 当前学生数: {test_class.get('currentStudentCount', 0)}")
                                print(f"  - 最大学生数: {test_class.get('maxStudentCount', 60)}")
                                
                                # 验证学生人数是否正确
                                expected_count = len(test_students)
                                actual_count = test_class.get('currentStudentCount', 0)
                                
                                if actual_count == expected_count:
                                    print(f"✅ 学生人数正确: {actual_count}/{expected_count}")
                                else:
                                    print(f"❌ 学生人数不正确: 实际 {actual_count}, 期望 {expected_count}")
                            else:
                                print("❌ 未找到测试班级")
        else:
            print(f"❌ 学生导入失败: {import_response.status_code} - {import_response.text}")
        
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
    print("开始测试学生人数功能...")
    success = test_student_count_feature()
    
    if success:
        print("\n🎉 学生人数功能测试完成！")
    else:
        print("\n❌ 测试失败，请检查错误信息。")
        sys.exit(1)