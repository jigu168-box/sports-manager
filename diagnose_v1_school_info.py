#!/usr/bin/env python3
"""
诊断V1学校信息API问题
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_backend_health():
    """测试后端健康状态"""
    print("=== 后端健康检查 ===")
    
    try:
        # 测试根路径
        response = requests.get(f"{BASE_URL}/")
        print(f"根路径 (/): {response.status_code}")
        
        # 测试健康检查
        response = requests.get(f"{BASE_URL}/health")
        print(f"健康检查 (/health): {response.status_code}")
        if response.status_code == 200:
            print(f"健康状态: {response.json()}")
        
        # 测试V1 API根路径
        response = requests.get(f"{BASE_URL}/api/v1/")
        print(f"V1 API根路径 (/api/v1/): {response.status_code}")
        
        # 测试V2 API根路径
        response = requests.get(f"{BASE_URL}/api/v2/")
        print(f"V2 API根路径 (/api/v2/): {response.status_code}")
        
    except Exception as e:
        print(f"后端连接失败: {e}")
        return False
    
    return True

def test_v1_auth():
    """测试V1认证"""
    print("\n=== V1认证测试 ===")
    
    try:
        # 测试V1登录
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        print(f"V1登录: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            print(f"V1 Token获取成功: {token[:20]}...")
            return token
        else:
            print(f"V1登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"V1认证异常: {e}")
        return None

def test_v1_routes_with_token(token):
    """使用token测试V1路由"""
    print("\n=== V1路由测试 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 测试一些已知的V1路由
    test_routes = [
        "/api/v1/auth/me",
        "/api/v1/students/",
        "/api/v1/classes/",
        "/api/v1/school/info",
        "/api/v1/debug/school-info"
    ]
    
    for route in test_routes:
        try:
            response = requests.get(f"{BASE_URL}{route}", headers=headers)
            print(f"{route}: {response.status_code}")
            
            if response.status_code == 200:
                print(f"  ✅ 成功")
            elif response.status_code == 404:
                print(f"  ❌ 路由不存在")
            elif response.status_code == 403:
                print(f"  ⚠️  权限不足")
            elif response.status_code == 401:
                print(f"  ⚠️  未授权")
            else:
                print(f"  ❓ 其他错误: {response.text[:100]}")
                
        except Exception as e:
            print(f"{route}: 请求异常 - {e}")

def test_v2_comparison():
    """对比测试V2功能"""
    print("\n=== V2对比测试 ===")
    
    try:
        # V2登录
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{BASE_URL}/api/v2/auth/login", json=login_data)
        print(f"V2登录: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # 测试V2学生API
            response = requests.get(f"{BASE_URL}/api/v2/academic/students", headers=headers)
            print(f"V2学生API: {response.status_code}")
            
            # 测试V2班级API
            response = requests.get(f"{BASE_URL}/api/v2/academic/classes", headers=headers)
            print(f"V2班级API: {response.status_code}")
            
        else:
            print(f"V2登录失败: {response.text}")
            
    except Exception as e:
        print(f"V2测试异常: {e}")

def check_backend_logs():
    """检查后端可能的错误信息"""
    print("\n=== 后端状态检查 ===")
    
    try:
        # 尝试访问一些调试端点
        response = requests.get(f"{BASE_URL}/api/v1/debug/school-info")
        print(f"调试端点（无认证）: {response.status_code}")
        
        if response.status_code == 401:
            print("  ✅ 调试端点需要认证（正常）")
        elif response.status_code == 404:
            print("  ❌ 调试端点不存在")
        else:
            print(f"  ❓ 调试端点响应: {response.text[:100]}")
            
    except Exception as e:
        print(f"调试端点检查异常: {e}")

def main():
    """主诊断函数"""
    print("V1学校信息API诊断工具")
    print("=" * 50)
    
    # 1. 后端健康检查
    if not test_backend_health():
        print("❌ 后端服务不可用，终止诊断")
        return
    
    # 2. V1认证测试
    v1_token = test_v1_auth()
    
    # 3. V1路由测试
    if v1_token:
        test_v1_routes_with_token(v1_token)
    else:
        print("⚠️  无法获取V1 token，跳过路由测试")
    
    # 4. V2对比测试
    test_v2_comparison()
    
    # 5. 后端状态检查
    check_backend_logs()
    
    print("\n" + "=" * 50)
    print("诊断完成")
    
    # 总结
    print("\n=== 诊断总结 ===")
    if v1_token:
        print("✅ V1认证正常")
        print("⚠️  需要进一步检查V1学校信息API路由")
        print("💡 建议：检查后端代码中的路由注册和数据库连接")
    else:
        print("❌ V1认证失败")
        print("💡 建议：检查V1认证系统和用户数据")

if __name__ == "__main__":
    main()