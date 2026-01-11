#!/usr/bin/env python3
"""
V2 班级管理完整功能测试
测试所有V2班级管理功能，包括新增的批量删除和导出功能
"""

import requests
import json
import sys
import time
from datetime import datetime

# 配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """测试登录获取token"""
    print("🔐 测试登录...")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        print(f"登录响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get('access_token')
            print(f"✅ 登录成功，获取到token: {token[:20]}...")
            return token
        else:
            print(f"❌ 登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return None

def test_class_list(token):
    """测试获取班级列表"""
    print("\n📋 测试获取班级列表...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 测试基本列表
        response = requests.get(f"{API_BASE}/academic/classes/", headers=headers)
        print(f"班级列表响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 获取班级列表成功")
            print(f"   总数: {result.get('total', 0)}")
            print(f"   当前页: {result.get('page', 1)}")
            print(f"   每页数量: {result.get('page_size', 10)}")
            print(f"   班级数量: {len(result.get('items', []))}")
            
            # 显示前几个班级
            items = result.get('items', [])
            for i, class_item in enumerate(items[:3]):
                print(f"   班级{i+1}: {class_item.get('class_code')} - {class_item.get('class_name')}")
            
            return result
        else:
            print(f"❌ 获取班级列表失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 获取班级列表异常: {e}")
        return None

def test_create_class(token):
    """测试创建班级"""
    print("\n➕ 测试创建班级...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 创建测试班级数据
    class_data = {
        "class_code": "11015",  # 使用不同的编码避免冲突
        "class_name": "一年级主校区5班",
        "grade": "1",
        "grade_level": 1,
        "academic_year": "2024-2025",
        "class_teacher_name": "张老师",
        "assistant_teacher_name": "李老师",
        "classroom": "教学楼A105",
        "max_student_count": 50,
        "status": "active",
        "description": "测试班级"
    }
    
    try:
        response = requests.post(f"{API_BASE}/academic/classes/", json=class_data, headers=headers)
        print(f"创建班级响应状态: {response.status_code}")
        
        if response.status_code == 201:
            result = response.json()
            print(f"✅ 创建班级成功")
            print(f"   班级ID: {result.get('id')}")
            print(f"   班级编码: {result.get('class_code')}")
            print(f"   班级名称: {result.get('class_name')}")
            return result
        else:
            print(f"❌ 创建班级失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 创建班级异常: {e}")
        return None

def test_update_class(token, class_id):
    """测试更新班级"""
    print(f"\n✏️ 测试更新班级 (ID: {class_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 更新数据
    update_data = {
        "class_teacher_name": "王老师",
        "assistant_teacher_name": "赵老师",
        "classroom": "教学楼A103",
        "description": "更新后的测试班级"
    }
    
    try:
        response = requests.put(f"{API_BASE}/academic/classes/{class_id}", json=update_data, headers=headers)
        print(f"更新班级响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 更新班级成功")
            print(f"   班主任: {result.get('class_teacher_name')}")
            print(f"   副班主任: {result.get('assistant_teacher_name')}")
            print(f"   教室: {result.get('classroom')}")
            return result
        else:
            print(f"❌ 更新班级失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 更新班级异常: {e}")
        return None

def test_class_detail(token, class_id):
    """测试获取班级详情"""
    print(f"\n🔍 测试获取班级详情 (ID: {class_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/academic/classes/{class_id}", headers=headers)
        print(f"班级详情响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 获取班级详情成功")
            print(f"   班级编码: {result.get('class_code')}")
            print(f"   班级名称: {result.get('class_name')}")
            print(f"   年级: {result.get('grade')}")
            print(f"   学年: {result.get('academic_year')}")
            print(f"   班主任: {result.get('class_teacher_name')}")
            print(f"   副班主任: {result.get('assistant_teacher_name')}")
            print(f"   教室: {result.get('classroom')}")
            print(f"   状态: {result.get('status')}")
            return result
        else:
            print(f"❌ 获取班级详情失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 获取班级详情异常: {e}")
        return None

def test_class_search(token):
    """测试班级搜索功能"""
    print("\n🔍 测试班级搜索功能...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试不同的搜索参数
    search_params = [
        {"search": "一年级"},
        {"grade": "1"},
        {"academic_year": "2024-2025"},
        {"status": "active"}
    ]
    
    for params in search_params:
        try:
            response = requests.get(f"{API_BASE}/academic/classes/", params=params, headers=headers)
            print(f"搜索参数 {params} 响应状态: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 搜索成功，找到 {result.get('total', 0)} 个班级")
            else:
                print(f"❌ 搜索失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 搜索异常: {e}")

def test_class_export(token):
    """测试班级导出功能"""
    print("\n📤 测试班级导出功能...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试Excel导出
    try:
        response = requests.get(f"{API_BASE}/academic/classes/export", 
                              params={"format": "excel"}, 
                              headers=headers)
        print(f"Excel导出响应状态: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ Excel导出成功")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Length: {len(response.content)} bytes")
            
            # 保存文件
            with open("test_classes_export.xlsx", "wb") as f:
                f.write(response.content)
            print("   文件已保存为: test_classes_export.xlsx")
        else:
            print(f"❌ Excel导出失败: {response.text}")
            
    except Exception as e:
        print(f"❌ Excel导出异常: {e}")
    
    # 测试CSV导出
    try:
        response = requests.get(f"{API_BASE}/academic/classes/export", 
                              params={"format": "csv"}, 
                              headers=headers)
        print(f"CSV导出响应状态: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ CSV导出成功")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Length: {len(response.content)} bytes")
            
            # 保存文件
            with open("test_classes_export.csv", "wb") as f:
                f.write(response.content)
            print("   文件已保存为: test_classes_export.csv")
        else:
            print(f"❌ CSV导出失败: {response.text}")
            
    except Exception as e:
        print(f"❌ CSV导出异常: {e}")

def test_class_codes_api(token):
    """测试班级编码工具API"""
    print("\n🔧 测试班级编码工具API...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试生成班级编码
    try:
        params = {
            "grade": "1",
            "campus": "主校区",
            "class_number": 3
        }
        response = requests.get(f"{API_BASE}/academic/classes/codes/generate", 
                              params=params, headers=headers)
        print(f"生成编码响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 生成编码成功: {result.get('code')}")
            print(f"   完整名称: {result.get('info', {}).get('full_name')}")
        else:
            print(f"❌ 生成编码失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 生成编码异常: {e}")
    
    # 测试解析班级编码
    try:
        class_code = "11013"
        response = requests.get(f"{API_BASE}/academic/classes/codes/parse/{class_code}", 
                              headers=headers)
        print(f"解析编码响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 解析编码成功")
            print(f"   编码: {result.get('code')}")
            print(f"   完整名称: {result.get('full_name')}")
        else:
            print(f"❌ 解析编码失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 解析编码异常: {e}")

def test_delete_class(token, class_id):
    """测试删除班级"""
    print(f"\n🗑️ 测试删除班级 (ID: {class_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.delete(f"{API_BASE}/academic/classes/{class_id}", headers=headers)
        print(f"删除班级响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 删除班级成功: {result.get('message')}")
            return True
        else:
            print(f"❌ 删除班级失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 删除班级异常: {e}")
        return False

def test_batch_delete_classes(token):
    """测试批量删除班级"""
    print("\n🗑️ 测试批量删除班级...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.delete(f"{API_BASE}/academic/classes/deleteAll", headers=headers)
        print(f"批量删除响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 批量删除成功: {result.get('message')}")
            return True
        else:
            print(f"❌ 批量删除失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 批量删除异常: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("🧪 V2 班级管理完整功能测试")
    print("=" * 60)
    
    # 1. 登录获取token
    token = test_login()
    if not token:
        print("❌ 无法获取token，测试终止")
        return
    
    # 2. 获取班级列表
    class_list = test_class_list(token)
    
    # 3. 创建班级
    new_class = test_create_class(token)
    class_id = new_class.get('id') if new_class else None
    
    if class_id:
        # 4. 更新班级
        test_update_class(token, class_id)
        
        # 5. 获取班级详情
        test_class_detail(token, class_id)
    
    # 6. 搜索功能测试
    test_class_search(token)
    
    # 7. 班级编码工具测试
    test_class_codes_api(token)
    
    # 8. 导出功能测试
    test_class_export(token)
    
    # 9. 删除单个班级
    if class_id:
        test_delete_class(token, class_id)
    
    # 10. 批量删除测试（谨慎使用）
    print("\n⚠️ 批量删除测试（将删除所有班级）")
    confirm = input("是否继续批量删除测试？(y/N): ")
    if confirm.lower() == 'y':
        test_batch_delete_classes(token)
    else:
        print("跳过批量删除测试")
    
    print("\n" + "=" * 60)
    print("🎉 V2 班级管理功能测试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()