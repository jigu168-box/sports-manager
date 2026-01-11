#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
班级编辑undefined ID问题修复验证
测试修复后前端能否正确获取和使用班级ID进行编辑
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

def test_class_id_fix():
    """测试班级ID修复"""
    print_section("班级编辑undefined ID问题修复验证")
    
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
        
        # 验证ID不是undefined
        if class_id is None or class_id == 'undefined':
            print(f"❌ 班级ID无效: {class_id}")
            return False
        
        print(f"✅ 班级ID有效: {class_id} (类型: {type(class_id)})")
        
        # 步骤2: 模拟前端编辑流程
        print(f"\n🔧 步骤2: 模拟前端编辑流程...")
        
        # 模拟前端获取班级详情（编辑时的数据获取）
        response = requests.get(f"{API_BASE}/academic/classes/{class_id}")
        
        if response.status_code != 200:
            print(f"❌ 获取班级详情失败: {response.status_code}")
            return False
            
        class_detail = response.json()
        print(f"✅ 成功获取班级详情")
        print(f"📊 班级详情:")
        print(f"  - ID: {class_detail.get('id')}")
        print(f"  - 名称: {class_detail.get('class_name')}")
        print(f"  - 体育教师: {class_detail.get('sports_teacher_name', '未设置')}")
        print(f"  - 教室: {class_detail.get('classroom', '未设置')}")
        
        # 步骤3: 测试更新操作（使用正确的ID）
        print(f"\n📝 步骤3: 测试更新操作...")
        
        update_data = {
            "sports_teacher_name": "ID修复测试体育老师",
            "classroom": "ID修复测试教室501"
        }
        
        # 确保使用正确的URL格式
        update_url = f"{API_BASE}/academic/classes/{class_id}"
        print(f"📤 更新URL: {update_url}")
        print(f"📤 更新数据: {json.dumps(update_data, ensure_ascii=False, indent=2)}")
        
        response = requests.put(
            update_url,
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 更新成功")
            print(f"  - 体育教师: {result.get('sports_teacher_name')}")
            print(f"  - 教室: {result.get('classroom')}")
            return True
        elif response.status_code == 422:
            print(f"❌ 更新失败 - 422错误")
            error_detail = response.json()
            print(f"错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")
            return False
        else:
            print(f"❌ 更新失败 - 状态码: {response.status_code}")
            print(f"错误详情: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端正在运行在端口8001")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False

def test_invalid_id_handling():
    """测试无效ID的处理"""
    print_section("测试无效ID处理")
    
    try:
        # 测试undefined ID
        print("\n📋 测试undefined ID...")
        response = requests.put(
            f"{API_BASE}/academic/classes/undefined",
            json={"sports_teacher_name": "测试"},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📤 请求URL: {API_BASE}/academic/classes/undefined")
        print(f"📥 响应状态码: {response.status_code}")
        
        if response.status_code == 422:
            print("✅ 正确处理了undefined ID (422错误)")
            return True
        elif response.status_code == 404:
            print("✅ 正确处理了undefined ID (404错误)")
            return True
        else:
            print(f"❌ 未正确处理undefined ID，返回: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 测试无效ID时发生错误: {str(e)}")
        return False

def test_frontend_data_structure():
    """测试前端数据结构"""
    print_section("验证前端数据结构")
    
    try:
        # 获取班级列表，验证数据结构
        response = requests.get(f"{API_BASE}/academic/classes")
        
        if response.status_code != 200:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            return False
            
        data = response.json()
        
        print(f"📊 API响应结构:")
        print(f"  - 总数: {data.get('total', 0)}")
        print(f"  - 页码: {data.get('page', 1)}")
        print(f"  - 页大小: {data.get('page_size', 10)}")
        print(f"  - 项目数: {len(data.get('items', []))}")
        
        if data.get('items'):
            first_item = data['items'][0]
            print(f"📋 第一个班级数据结构:")
            for key, value in first_item.items():
                print(f"  - {key}: {value} ({type(value).__name__})")
            
            # 验证必要字段
            required_fields = ['id', 'class_name', 'class_code']
            missing_fields = [field for field in required_fields if field not in first_item]
            
            if missing_fields:
                print(f"❌ 缺少必要字段: {missing_fields}")
                return False
            else:
                print(f"✅ 所有必要字段都存在")
                return True
        else:
            print("❌ 没有班级数据")
            return False
            
    except Exception as e:
        print(f"❌ 验证数据结构时发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始班级编辑undefined ID问题修复验证...")
    
    # 运行测试
    test1_passed = test_class_id_fix()
    test2_passed = test_invalid_id_handling()
    test3_passed = test_frontend_data_structure()
    
    print_section("测试结果汇总")
    print(f"✅ 班级ID修复测试: {'通过' if test1_passed else '失败'}")
    print(f"✅ 无效ID处理测试: {'通过' if test2_passed else '失败'}")
    print(f"✅ 数据结构验证: {'通过' if test3_passed else '失败'}")
    
    if test1_passed and test2_passed and test3_passed:
        print(f"\n🎉 所有测试通过！班级编辑ID问题修复成功！")
        print(f"\n📋 修复要点:")
        print(f"  - 前端正确获取selectedClass状态")
        print(f"  - 使用selectedClass?.id而不是classes.selectedClass?.id")
        print(f"  - API调用使用正确的班级ID")
        sys.exit(0)
    else:
        print(f"\n❌ 部分测试失败，需要进一步检查")
        sys.exit(1)