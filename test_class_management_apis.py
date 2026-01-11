#!/usr/bin/env python3
"""
测试班级管理API功能
"""

import requests
import json

BASE_URL = "http://localhost:8003"

def test_login():
    """测试登录获取令牌"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"username": "admin_user", "password": "admin123"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 登录成功")
            return data.get("access_token")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 登录异常: {str(e)}")
        return None

def test_refresh_student_count(token):
    """测试刷新学生人数"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/v1/classes/refresh-student-count",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 刷新学生人数成功")
            print(f"   消息: {data.get('message')}")
            return True
        else:
            print(f"❌ 刷新学生人数失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 刷新学生人数异常: {str(e)}")
        return False

def test_clear_all_classes(token):
    """测试清除全部班级"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.delete(
            f"{BASE_URL}/api/v1/classes/clear-all",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 清除全部班级成功")
            print(f"   消息: {data.get('message')}")
            print(f"   删除数量: {data.get('deleted_count')}")
            return True
        else:
            print(f"❌ 清除全部班级失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 清除全部班级异常: {str(e)}")
        return False

def test_get_classes(token):
    """测试获取班级列表"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(
            f"{BASE_URL}/api/v1/classes/?page=1&page_size=10",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 获取班级列表成功")
            print(f"   总班级数: {data.get('total')}")
            return True
        else:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 获取班级列表异常: {str(e)}")
        return False

def main():
    print("🚀 班级管理API测试")
    
    # 测试登录
    token = test_login()
    if not token:
        return False
    
    # 测试获取班级列表
    if not test_get_classes(token):
        return False
    
    # 测试刷新学生人数
    if not test_refresh_student_count(token):
        return False
    
    # 测试清除全部班级（谨慎使用）
    print("\n⚠️  注意：清除全部班级是危险操作，跳过测试")
    # if not test_clear_all_classes(token):
    #     return False
    
    print("🎉 班级管理API测试通过！")
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)