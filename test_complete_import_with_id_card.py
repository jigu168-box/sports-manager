#!/usr/bin/env python3
"""
完整导入测试 - 验证身份证号自动填充功能
测试从学籍号中提取身份证号并正确保存到数据库
"""

import sys
import os
import json
import requests
from pathlib import Path

def test_complete_import_with_id_card():
    """测试完整的导入流程，包含身份证号自动填充"""
    print("🧪 测试完整导入流程 - 身份证号自动填充")
    print("=" * 60)
    
    # 测试数据 - 包含G+身份证号格式的学籍号
    test_students = [
        {
            "姓名": "张三",
            "学籍号": "G11010619900101001X",  # G + 身份证号
            "性别": "男",
            "民族": "汉族",
            "班级编号": "11011"  # 一年级主校区1班
        },
        {
            "姓名": "李四", 
            "学籍号": "G44030219950215002X",  # G + 身份证号
            "性别": "女",
            "民族": "汉族",
            "班级编号": "11011"  # 同一个班级
        },
        {
            "姓名": "王五",
            "学籍号": "G32010219881010001X",  # G + 身份证号
            "性别": "男",
            "民族": "汉族",
            "班级编号": "12011"  # 二年级主校区1班
        }
    ]
    
    # API配置
    base_url = "http://localhost:8000"
    
    # 1. 先登录获取token
    print("🔐 步骤1: 用户登录")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ 登录成功")
        else:
            print(f"❌ 登录失败: {login_response.status_code}")
            print(f"响应: {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ 登录请求异常: {str(e)}")
        return False
    
    # 2. 批量导入学生
    print("\n📥 步骤2: 批量导入学生")
    import_data = {
        "students": test_students,
        "mode": "replace",  # 替换模式
        "auto_create_classes": True
    }
    
    try:
        import_response = requests.post(
            f"{base_url}/api/v2/students/batch-import",
            json=import_data,
            headers=headers
        )
        
        if import_response.status_code == 200:
            result = import_response.json()
            print("✅ 导入请求成功")
            print(f"导入结果: {result['message']}")
            
            # 检查导入统计
            data = result.get('data', {})
            print(f"总计: {data.get('total', 0)}")
            print(f"成功: {data.get('success', 0)}")
            print(f"失败: {len(data.get('errors', []))}")
            
            if data.get('errors'):
                print("错误信息:")
                for error in data['errors']:
                    print(f"  - {error}")
        else:
            print(f"❌ 导入失败: {import_response.status_code}")
            print(f"响应: {import_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 导入请求异常: {str(e)}")
        return False
    
    # 3. 验证导入结果 - 检查身份证号是否正确填充
    print("\n🔍 步骤3: 验证身份证号填充结果")
    
    try:
        # 获取学生列表
        students_response = requests.get(
            f"{base_url}/api/v2/students/?page_size=50",
            headers=headers
        )
        
        if students_response.status_code == 200:
            students_data = students_response.json()
            students = students_data.get('items', [])
            
            print(f"✅ 获取到 {len(students)} 个学生")
            
            # 验证每个学生的身份证号
            success_count = 0
            for student in students:
                name = student.get('name', student.get('real_name', '未知'))
                student_no = student.get('student_no', '')
                id_card = student.get('id_card', '')
                class_name = student.get('class_name', '未分配')
                
                print(f"\n👤 学生: {name}")
                print(f"  学籍号: {student_no}")
                print(f"  身份证号: {id_card}")
                print(f"  班级: {class_name}")
                
                # 检查身份证号是否正确提取
                if student_no.startswith('G') and len(student_no) == 19:
                    expected_id_card = student_no[1:]  # 去掉G
                    if id_card == expected_id_card:
                        print("  ✅ 身份证号提取正确")
                        success_count += 1
                    else:
                        print(f"  ❌ 身份证号提取错误，期望: {expected_id_card}")
                elif not student_no.startswith('G'):
                    print("  ℹ️  非G格式学籍号，无需提取身份证号")
                    success_count += 1
                else:
                    print("  ⚠️  学籍号格式异常")
            
            print(f"\n📊 身份证号验证结果:")
            print(f"成功: {success_count}/{len(students)}")
            print(f"成功率: {success_count/len(students)*100:.1f}%" if students else "0%")
            
            return success_count == len(students)
            
        else:
            print(f"❌ 获取学生列表失败: {students_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 验证请求异常: {str(e)}")
        return False

def test_backend_direct():
    """直接测试后端函数"""
    print("\n🔧 直接测试后端函数")
    print("=" * 30)
    
    try:
        # 添加backend目录到路径
        backend_dir = Path(__file__).parent / "backend"
        sys.path.insert(0, str(backend_dir))
        
        from routes.v2.academic.students import format_student_data_fast
        
        # 测试数据
        test_data = {
            "姓名": "测试学生",
            "学籍号": "G11010619900101001X",
            "性别": "男",
            "民族": "汉族"
        }
        
        print(f"输入数据: {test_data}")
        
        # 调用格式化函数
        result = format_student_data_fast(test_data)
        
        print(f"格式化结果: {result}")
        
        # 检查身份证号
        expected_id_card = "11010619900101001X"
        actual_id_card = result.get('id_card')
        
        if actual_id_card == expected_id_card:
            print("✅ 身份证号提取正确")
            return True
        else:
            print(f"❌ 身份证号提取错误，期望: {expected_id_card}, 实际: {actual_id_card}")
            return False
            
    except Exception as e:
        print(f"❌ 直接测试异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 开始完整导入测试 - 身份证号自动填充")
    
    # 先测试后端函数
    backend_success = test_backend_direct()
    
    # 再测试完整API流程
    if backend_success:
        print("\n" + "="*60)
        api_success = test_complete_import_with_id_card()
        
        print(f"\n🏁 测试完成")
        print(f"后端函数测试: {'✅ 通过' if backend_success else '❌ 失败'}")
        print(f"完整API测试: {'✅ 通过' if api_success else '❌ 失败'}")
        
        if backend_success and api_success:
            print("🎉 所有测试通过！身份证号自动填充功能完全正常")
        else:
            print("⚠️  部分测试失败，需要进一步检查")
    else:
        print("❌ 后端函数测试失败，跳过API测试")