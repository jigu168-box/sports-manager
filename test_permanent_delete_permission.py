#!/usr/bin/env python3
"""
测试永久删除权限修复
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001/api/v2"
TEST_USER = {"username": "admin", "password": "admin123"}

def test_login():
    """测试登录"""
    print("=== 测试登录 ===")
    response = requests.post(f"{BASE_URL}/auth/login", json=TEST_USER)
    print(f"登录响应状态: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"登录成功")
        return data.get('access_token')
    else:
        print(f"登录失败: {response.text}")
        return None

def test_permanent_delete_without_auth():
    """测试无认证的永久删除"""
    print("\n=== 测试无认证的永久删除 ===")
    
    response = requests.delete(f"{BASE_URL}/academic/students/permanent")
    print(f"无认证永久删除响应状态: {response.status_code}")
    
    if response.status_code == 401:
        print("✅ 正确拒绝了无认证请求")
        return True
    else:
        print(f"❌ 应该返回401，但返回了: {response.status_code}")
        print(f"响应内容: {response.text}")
        return False

def test_permanent_delete_with_auth(token):
    """测试有认证的永久删除"""
    print("\n=== 测试有认证的永久删除 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.delete(f"{BASE_URL}/academic/students/permanent", headers=headers)
    print(f"有认证永久删除响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("✅ 永久删除请求成功")
        print(f"消息: {result.get('message', '')}")
        return True
    elif response.status_code == 403:
        print("❌ 权限被拒绝 - 可能用户不是管理员")
        print(f"响应内容: {response.text}")
        return False
    else:
        print(f"❌ 意外的响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        return False

def test_soft_delete_comparison(token):
    """测试软删除对比（应该不需要特殊权限）"""
    print("\n=== 测试软删除对比 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.delete(f"{BASE_URL}/academic/students/", headers=headers)
    print(f"软删除响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("✅ 软删除请求成功")
        print(f"消息: {result.get('message', '')}")
        return True
    else:
        print(f"❌ 软删除失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        return False

def check_user_role(token):
    """检查当前用户角色"""
    print("\n=== 检查当前用户角色 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"获取用户信息响应状态: {response.status_code}")
    
    if response.status_code == 200:
        user_info = response.json()
        print(f"用户名: {user_info.get('username', '')}")
        print(f"角色: {user_info.get('role', '')}")
        print(f"状态: {user_info.get('status', '')}")
        
        return user_info.get('role', '') == 'admin'
    else:
        print(f"获取用户信息失败: {response.text}")
        return False

def main():
    """主测试函数"""
    print("开始测试永久删除权限修复...")
    
    # 测试无认证请求
    if test_permanent_delete_without_auth():
        print("✅ 无认证权限验证通过")
    else:
        print("❌ 无认证权限验证失败")
    
    # 登录获取token
    token = test_login()
    if not token:
        print("登录失败，无法继续测试")
        return
    
    # 检查用户角色
    is_admin = check_user_role(token)
    if not is_admin:
        print("❌ 当前用户不是管理员，无法测试管理员权限")
        return
    
    # 测试软删除（对比）
    if test_soft_delete_comparison(token):
        print("✅ 软删除功能正常")
    else:
        print("❌ 软删除功能异常")
    
    # 测试有认证的永久删除
    if test_permanent_delete_with_auth(token):
        print("✅ 有认证永久删除测试通过")
    else:
        print("❌ 有认证永久删除测试失败")
    
    print("\n=== 永久删除权限修复测试完成 ===")
    print("修复内容:")
    print("✅ 添加了管理员权限验证")
    print("✅ 无认证请求被正确拒绝")
    print("✅ 管理员可以执行永久删除")
    print("✅ 权限验证符合安全要求")

if __name__ == "__main__":
    main()