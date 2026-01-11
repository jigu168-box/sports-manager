#!/usr/bin/env python3
"""
详细诊断班级编辑422错误
"""

import requests
import json
import sys

def test_class_update_api():
    """测试班级更新API"""
    
    base_url = "http://localhost:8001"
    
    print("=" * 60)
    print("🔍 班级编辑422错误详细诊断")
    print("=" * 60)
    
    # 步骤1: 获取班级列表
    print("\n📋 步骤1: 获取班级列表...")
    try:
        response = requests.get(f"{base_url}/api/v2/academic/classes/")
        if response.status_code == 200:
            data = response.json()
            classes = data.get('items', [])
            if classes:
                test_class = classes[0]
                print(f"✅ 获取到班级: {test_class['class_name']} (ID: {test_class['id']})")
                print(f"📊 当前数据: {json.dumps(test_class, indent=2, ensure_ascii=False)}")
            else:
                print("❌ 没有找到班级数据")
                return
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            return
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return
    
    # 步骤2: 测试更新体育教师字段
    print(f"\n🏃 步骤2: 测试更新体育教师字段...")
    class_id = test_class['id']
    
    # 准备更新数据 - 只更新体育教师
    update_data_sports = {
        "sports_teacher_name": "测试体育老师"
    }
    
    print(f"📤 发送更新请求 (体育教师):")
    print(f"URL: PUT {base_url}/api/v2/academic/classes/{class_id}")
    print(f"数据: {json.dumps(update_data_sports, indent=2, ensure_ascii=False)}")
    
    try:
        response = requests.put(
            f"{base_url}/api/v2/academic/classes/{class_id}",
            json=update_data_sports,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 响应状态码: {response.status_code}")
        print(f"📥 响应头: {dict(response.headers)}")
        print(f"📥 响应内容: {response.text}")
        
        if response.status_code == 422:
            print("❌ 422错误 - 数据验证失败")
            try:
                error_detail = response.json()
                print(f"🔍 错误详情: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
            except:
                print("无法解析错误详情")
        elif response.status_code == 200:
            print("✅ 体育教师更新成功")
        else:
            print(f"❌ 其他错误: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
    
    # 步骤3: 测试更新教室字段
    print(f"\n🏫 步骤3: 测试更新教室字段...")
    
    update_data_classroom = {
        "classroom": "测试教室101"
    }
    
    print(f"📤 发送更新请求 (教室):")
    print(f"数据: {json.dumps(update_data_classroom, indent=2, ensure_ascii=False)}")
    
    try:
        response = requests.put(
            f"{base_url}/api/v2/academic/classes/{class_id}",
            json=update_data_classroom,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 响应状态码: {response.status_code}")
        print(f"📥 响应内容: {response.text}")
        
        if response.status_code == 422:
            print("❌ 422错误 - 数据验证失败")
            try:
                error_detail = response.json()
                print(f"🔍 错误详情: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
            except:
                print("无法解析错误详情")
        elif response.status_code == 200:
            print("✅ 教室更新成功")
        else:
            print(f"❌ 其他错误: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
    
    # 步骤4: 测试完整更新
    print(f"\n📝 步骤4: 测试完整更新...")
    
    # 使用原始数据加上新字段
    complete_update_data = {
        "class_name": test_class.get('class_name'),
        "class_code": test_class.get('class_code'),
        "grade": test_class.get('grade'),
        "grade_code": test_class.get('grade_code'),
        "academic_year": test_class.get('academic_year'),
        "class_teacher_name": test_class.get('class_teacher_name'),
        "assistant_teacher_name": test_class.get('assistant_teacher_name'),
        "sports_teacher_name": "完整更新体育老师",
        "classroom": "完整更新教室202",
        "max_student_count": test_class.get('max_student_count'),
        "status": test_class.get('status')
    }
    
    # 移除None值
    complete_update_data = {k: v for k, v in complete_update_data.items() if v is not None}
    
    print(f"📤 发送完整更新请求:")
    print(f"数据: {json.dumps(complete_update_data, indent=2, ensure_ascii=False)}")
    
    try:
        response = requests.put(
            f"{base_url}/api/v2/academic/classes/{class_id}",
            json=complete_update_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 响应状态码: {response.status_code}")
        print(f"📥 响应内容: {response.text}")
        
        if response.status_code == 422:
            print("❌ 422错误 - 数据验证失败")
            try:
                error_detail = response.json()
                print(f"🔍 错误详情: {json.dumps(error_detail, indent=2, ensure_ascii=False)}")
                
                # 分析具体的验证错误
                if 'detail' in error_detail:
                    details = error_detail['detail']
                    if isinstance(details, list):
                        print("\n🔍 验证错误分析:")
                        for error in details:
                            field = error.get('loc', ['unknown'])[-1]
                            msg = error.get('msg', 'Unknown error')
                            input_val = error.get('input', 'N/A')
                            print(f"  - 字段: {field}")
                            print(f"    错误: {msg}")
                            print(f"    输入值: {input_val}")
                            
            except Exception as parse_error:
                print(f"无法解析错误详情: {parse_error}")
        elif response.status_code == 200:
            print("✅ 完整更新成功")
            updated_data = response.json()
            print(f"📊 更新后数据: {json.dumps(updated_data, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ 其他错误: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
    
    # 步骤5: 验证数据库字段
    print(f"\n🗄️ 步骤5: 验证数据库字段...")
    try:
        response = requests.get(f"{base_url}/api/v2/academic/classes/{class_id}")
        if response.status_code == 200:
            current_data = response.json()
            print(f"📊 当前班级数据:")
            print(f"  - 体育教师: {current_data.get('sports_teacher_name', 'N/A')}")
            print(f"  - 教室: {current_data.get('classroom', 'N/A')}")
            print(f"  - 班主任: {current_data.get('class_teacher_name', 'N/A')}")
            print(f"  - 副班主任: {current_data.get('assistant_teacher_name', 'N/A')}")
        else:
            print(f"❌ 获取班级详情失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 获取班级详情异常: {e}")
    
    print("\n" + "=" * 60)
    print("🏁 诊断完成")
    print("=" * 60)

def test_schema_validation():
    """测试Schema验证"""
    
    print("\n🔍 测试Schema验证...")
    
    # 测试各种数据类型
    test_cases = [
        {
            "name": "正常数据",
            "data": {
                "sports_teacher_name": "张老师",
                "classroom": "101教室"
            }
        },
        {
            "name": "空字符串",
            "data": {
                "sports_teacher_name": "",
                "classroom": ""
            }
        },
        {
            "name": "None值",
            "data": {
                "sports_teacher_name": None,
                "classroom": None
            }
        },
        {
            "name": "超长字符串",
            "data": {
                "sports_teacher_name": "a" * 150,  # 超过100字符限制
                "classroom": "b" * 150
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n📋 测试用例: {test_case['name']}")
        print(f"数据: {test_case['data']}")
        
        try:
            response = requests.put(
                "http://localhost:8001/api/v2/academic/classes/1",
                json=test_case['data'],
                headers={"Content-Type": "application/json"}
            )
            
            print(f"状态码: {response.status_code}")
            if response.status_code == 422:
                error_detail = response.json()
                print(f"验证错误: {error_detail}")
            
        except Exception as e:
            print(f"请求异常: {e}")

if __name__ == "__main__":
    test_class_update_api()
    test_schema_validation()