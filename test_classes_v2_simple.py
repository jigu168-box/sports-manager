#!/usr/bin/env python3
"""
V2 班级管理简单功能测试
快速验证核心功能是否正常工作
"""

import requests
import json
import time

# 配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_step(step_name, func):
    """测试步骤包装器"""
    print(f"\n🧪 {step_name}...")
    try:
        result = func()
        print(f"✅ {step_name} - 成功")
        return result
    except Exception as e:
        print(f"❌ {step_name} - 失败: {e}")
        return None

def login():
    """登录获取token"""
    response = requests.post(f"{API_BASE}/auth/login", 
                           json={"username": "admin", "password": "admin123"},
                           timeout=10)
    
    if response.status_code == 200:
        token = response.json().get('access_token')
        print(f"   Token: {token[:20]}...")
        return token
    else:
        raise Exception(f"登录失败: {response.status_code}")

def get_classes(token):
    """获取班级列表"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_BASE}/academic/classes/", headers=headers, timeout=10)
    
    if response.status_code == 200:
        result = response.json()
        print(f"   班级总数: {result.get('total', 0)}")
        return result
    else:
        raise Exception(f"获取班级列表失败: {response.status_code}")

def create_class(token):
    """创建班级"""
    headers = {"Authorization": f"Bearer {token}"}
    timestamp = int(time.time() % 1000)
    
    class_data = {
        "class_code": f"1101{timestamp % 10}",
        "class_name": f"测试班级{timestamp}",
        "grade": "1",
        "grade_level": 1,
        "academic_year": "2024-2025",
        "class_teacher_name": "测试老师",
        "max_student_count": 50,
        "status": "active"
    }
    
    response = requests.post(f"{API_BASE}/academic/classes/", 
                           json=class_data, headers=headers, timeout=10)
    
    if response.status_code == 201:
        result = response.json()
        print(f"   创建班级ID: {result.get('id')}")
        return result
    else:
        raise Exception(f"创建班级失败: {response.status_code} - {response.text[:100]}")

def generate_class_code(token):
    """生成班级编码"""
    headers = {"Authorization": f"Bearer {token}"}
    params = {"grade": "1", "campus": "主校区", "class_number": 3}
    
    response = requests.get(f"{API_BASE}/academic/classes/codes/generate", 
                          params=params, headers=headers, timeout=10)
    
    if response.status_code == 200:
        result = response.json()
        print(f"   生成编码: {result.get('code')}")
        return result
    else:
        raise Exception(f"生成编码失败: {response.status_code}")

def export_classes(token):
    """导出班级"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_BASE}/academic/classes/export", 
                          params={"format": "excel"}, headers=headers, timeout=15)
    
    if response.status_code == 200:
        print(f"   导出文件大小: {len(response.content)} bytes")
        return True
    else:
        raise Exception(f"导出失败: {response.status_code}")

def delete_class(token, class_id):
    """删除班级"""
    if not class_id:
        return True
        
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(f"{API_BASE}/academic/classes/{class_id}", 
                             headers=headers, timeout=10)
    
    if response.status_code == 200:
        print(f"   删除班级ID: {class_id}")
        return True
    else:
        raise Exception(f"删除失败: {response.status_code}")

def main():
    """主测试函数"""
    print("=" * 50)
    print("🧪 V2 班级管理简单功能测试")
    print("=" * 50)
    
    # 测试步骤
    token = test_step("登录", login)
    if not token:
        return
    
    test_step("获取班级列表", lambda: get_classes(token))
    
    new_class = test_step("创建班级", lambda: create_class(token))
    class_id = new_class.get('id') if new_class else None
    
    test_step("生成班级编码", lambda: generate_class_code(token))
    
    test_step("导出班级数据", lambda: export_classes(token))
    
    if class_id:
        test_step("删除班级", lambda: delete_class(token, class_id))
    
    print("\n" + "=" * 50)
    print("🎉 测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()