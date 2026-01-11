#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试V2删除功能
"""

import requests
import json

# API配置
BASE_URL = "http://localhost:8000"
API_V2_BASE = f"{BASE_URL}/api/v2"

def get_auth_token():
    """获取认证token"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 登录请求失败: {str(e)}")
        return None

def test_delete_endpoints():
    """测试删除端点"""
    
    print("🔐 获取认证token...")
    token = get_auth_token()
    if not token:
        print("❌ 无法获取token，测试终止")
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print("✅ 认证成功")
    
    # 测试获取学生列表
    print("\n📋 测试获取学生列表...")
    try:
        response = requests.get(f"{API_V2_BASE}/academic/students/", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 当前学生数量: {data.get('total', 0)}")
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
            print(f"响应: {response.text}")
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")
    
    # 测试清空学生（软删除）
    print("\n🧹 测试清空学生（软删除）...")
    try:
        response = requests.delete(f"{API_V2_BASE}/academic/students/", headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 200:
            print("✅ 软删除端点正常工作")
        else:
            print("❌ 软删除端点有问题")
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")
    
    # 测试永久删除学生
    print("\n💀 测试永久删除学生...")
    try:
        response = requests.delete(f"{API_V2_BASE}/academic/students/permanent", headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 200:
            print("✅ 永久删除端点正常工作")
        elif response.status_code == 422:
            print("⚠️  422错误 - 可能是权限或数据验证问题")
            # 解析错误详情
            try:
                error_data = response.json()
                print(f"错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
            except:
                pass
        else:
            print("❌ 永久删除端点有问题")
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")
    
    # 再次检查学生数量
    print("\n📊 检查最终学生数量...")
    try:
        response = requests.get(f"{API_V2_BASE}/academic/students/", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 最终学生数量: {data.get('total', 0)}")
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求失败: {str(e)}")

def main():
    print("🧪 V2删除功能测试")
    print("=" * 50)
    
    test_delete_endpoints()
    
    print("\n" + "=" * 50)
    print("测试完成")

if __name__ == "__main__":
    main()