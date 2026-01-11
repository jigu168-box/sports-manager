#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
班级编辑体育教师和教室字段修复验证测试
测试修复后的前端是否能正确编辑体育教师和教室字段
"""

import requests
import json
import sys
from datetime import datetime

# API配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def print_section(title):
    """打印分节标题"""
    print(f"\n{'='*60}")
    print(f"🔧 {title}")
    print('='*60)

def test_class_edit_fix():
    """测试班级编辑修复"""
    print_section("班级编辑体育教师和教室字段修复验证")
    
    try:
        # 步骤1: 获取班级列表
        print("\n📋 步骤1: 获取班级列表...")
        response = requests.get(f"{API_BASE}/academic/classes")
        
        if response.status_code != 200:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            return False
            
        classes_data = response.json()
        if not classes_data.get('items'):
            print("❌ 没有找到班级数据")
            return False
            
        test_class = classes_data['items'][0]
        class_id = test_class['id']
        print(f"✅ 获取到测试班级: {test_class['class_name']} (ID: {class_id})")
        
        # 显示当前数据
        print(f"📊 当前数据:")
        print(f"  - 体育教师: {test_class.get('sports_teacher_name', '未设置')}")
        print(f"  - 教室: {test_class.get('classroom', '未设置')}")
        print(f"  - 班主任: {test_class.get('class_teacher_name', '未设置')}")
        print(f"  - 副班主任: {test_class.get('assistant_teacher_name', '未设置')}")
        
        # 步骤2: 测试更新体育教师字段
        print(f"\n🏃 步骤2: 测试更新体育教师字段...")
        update_data = {
            "sports_teacher_name": "修复测试体育老师"
        }
        
        response = requests.put(
            f"{API_BASE}/academic/classes/{class_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📤 发送更新请求 (体育教师):")
        print(f"URL: PUT {API_BASE}/academic/classes/{class_id}")
        print(f"数据: {json.dumps(update_data, ensure_ascii=False, indent=2)}")
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 体育教师更新成功: {result.get('sports_teacher_name')}")
        else:
            print(f"❌ 体育教师更新失败")
            print(f"错误详情: {response.text}")
            return False
        
        # 步骤3: 测试更新教室字段
        print(f"\n🏫 步骤3: 测试更新教室字段...")
        update_data = {
            "classroom": "修复测试教室301"
        }
        
        response = requests.put(
            f"{API_BASE}/academic/classes/{class_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📤 发送更新请求 (教室):")
        print(f"数据: {json.dumps(update_data, ensure_ascii=False, indent=2)}")
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 教室更新成功: {result.get('classroom')}")
        else:
            print(f"❌ 教室更新失败")
            print(f"错误详情: {response.text}")
            return False
        
        # 步骤4: 测试模拟前端完整更新（不包含grade_level字段）
        print(f"\n📝 步骤4: 测试模拟前端完整更新...")
        
        # 模拟前端修复后的数据结构
        frontend_data = {
            "class_code": test_class.get('class_code'),
            "class_name": test_class.get('class_name'),
            "grade": test_class.get('grade'),
            "academic_year": test_class.get('academic_year'),
            "class_teacher_name": test_class.get('class_teacher_name'),
            "assistant_teacher_name": test_class.get('assistant_teacher_name'),
            "sports_teacher_name": "前端修复测试体育老师",
            "classroom": "前端修复测试教室401",
            "max_student_count": test_class.get('max_student_count', 50),
            "status": test_class.get('status', 'active')
        }
        
        response = requests.put(
            f"{API_BASE}/academic/classes/{class_id}",
            json=frontend_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📤 发送前端模拟更新请求:")
        print(f"数据: {json.dumps(frontend_data, ensure_ascii=False, indent=2)}")
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 前端模拟更新成功")
            print(f"  - 体育教师: {result.get('sports_teacher_name')}")
            print(f"  - 教室: {result.get('classroom')}")
        else:
            print(f"❌ 前端模拟更新失败")
            print(f"错误详情: {response.text}")
            return False
        
        # 步骤5: 验证最终数据
        print(f"\n🔍 步骤5: 验证最终数据...")
        response = requests.get(f"{API_BASE}/academic/classes/{class_id}")
        
        if response.status_code == 200:
            final_data = response.json()
            print(f"📊 最终验证数据:")
            print(f"  - 体育教师: {final_data.get('sports_teacher_name')}")
            print(f"  - 教室: {final_data.get('classroom')}")
            print(f"  - 班主任: {final_data.get('class_teacher_name')}")
            print(f"  - 副班主任: {final_data.get('assistant_teacher_name')}")
            
            # 检查是否更新成功
            if (final_data.get('sports_teacher_name') == "前端修复测试体育老师" and 
                final_data.get('classroom') == "前端修复测试教室401"):
                print(f"✅ 所有字段更新验证成功！")
                return True
            else:
                print(f"❌ 字段更新验证失败")
                return False
        else:
            print(f"❌ 获取最终数据失败: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端正在运行在端口8001")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False

def test_invalid_data():
    """测试无效数据的处理"""
    print_section("测试无效数据处理")
    
    try:
        # 获取第一个班级ID
        response = requests.get(f"{API_BASE}/academic/classes")
        if response.status_code != 200:
            print("❌ 无法获取班级列表")
            return False
            
        classes_data = response.json()
        if not classes_data.get('items'):
            print("❌ 没有找到班级数据")
            return False
            
        class_id = classes_data['items'][0]['id']
        
        # 测试包含grade_level字段（应该被拒绝）
        print("\n📋 测试包含无效字段 grade_level...")
        invalid_data = {
            "sports_teacher_name": "测试老师",
            "grade_level": 1,  # 这个字段不应该存在
            "classroom": "测试教室"
        }
        
        response = requests.put(
            f"{API_BASE}/academic/classes/{class_id}",
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📤 发送包含无效字段的请求:")
        print(f"数据: {json.dumps(invalid_data, ensure_ascii=False, indent=2)}")
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 422:
            print("✅ 正确拒绝了包含无效字段的请求")
            error_detail = response.json()
            print(f"错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
            return True
        else:
            print(f"❌ 应该拒绝无效字段，但返回了: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 测试无效数据时发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始班级编辑修复验证测试...")
    
    # 运行测试
    test1_passed = test_class_edit_fix()
    test2_passed = test_invalid_data()
    
    print_section("测试结果汇总")
    print(f"✅ 班级编辑功能测试: {'通过' if test1_passed else '失败'}")
    print(f"✅ 无效数据处理测试: {'通过' if test2_passed else '失败'}")
    
    if test1_passed and test2_passed:
        print(f"\n🎉 所有测试通过！班级编辑体育教师和教室字段修复成功！")
        sys.exit(0)
    else:
        print(f"\n❌ 部分测试失败，需要进一步检查")
        sys.exit(1)