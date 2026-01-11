#!/usr/bin/env python3
"""
诊断V2 API突然出现404错误的问题
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_backend_status():
    """测试后端状态"""
    print("=== 后端状态检查 ===")
    
    try:
        # 测试健康检查
        response = requests.get(f"{BASE_URL}/health")
        print(f"健康检查: {response.status_code}")
        if response.status_code == 200:
            health_data = response.json()
            print(f"健康状态: {json.dumps(health_data, ensure_ascii=False, indent=2)}")
        
        # 测试根路径
        response = requests.get(f"{BASE_URL}/")
        print(f"根路径: {response.status_code}")
        
    except Exception as e:
        print(f"后端连接失败: {e}")
        return False
    
    return True

def test_api_versions():
    """测试不同API版本的可用性"""
    print("\n=== API版本检查 ===")
    
    # 测试V1 API
    try:
        response = requests.get(f"{BASE_URL}/api/v1/")
        print(f"V1 API根路径: {response.status_code}")
    except Exception as e:
        print(f"V1 API测试失败: {e}")
    
    # 测试V2 API
    try:
        response = requests.get(f"{BASE_URL}/api/v2/")
        print(f"V2 API根路径: {response.status_code}")
    except Exception as e:
        print(f"V2 API测试失败: {e}")

def test_v1_routes():
    """测试V1路由"""
    print("\n=== V1路由测试 ===")
    
    # 先登录获取token
    try:
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # 测试V1路由
            v1_routes = [
                "/api/v1/auth/me",
                "/api/v1/students/",
                "/api/v1/classes/",
                "/api/v1/school/info"
            ]
            
            for route in v1_routes:
                try:
                    response = requests.get(f"{BASE_URL}{route}", headers=headers)
                    print(f"{route}: {response.status_code}")
                except Exception as e:
                    print(f"{route}: 请求失败 - {e}")
        else:
            print(f"V1登录失败: {response.status_code}")
            
    except Exception as e:
        print(f"V1路由测试失败: {e}")

def test_v2_routes():
    """测试V2路由"""
    print("\n=== V2路由测试 ===")
    
    # 先测试V2登录
    try:
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{BASE_URL}/api/v2/auth/login", json=login_data)
        print(f"V2登录: {response.status_code}")
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # 测试V2路由
            v2_routes = [
                "/api/v2/auth/me",
                "/api/v2/academic/students/",
                "/api/v2/academic/classes/",
                "/api/v2/admin/users/"
            ]
            
            for route in v2_routes:
                try:
                    response = requests.get(f"{BASE_URL}{route}", headers=headers)
                    print(f"{route}: {response.status_code}")
                except Exception as e:
                    print(f"{route}: 请求失败 - {e}")
        else:
            print(f"V2登录失败: {response.text}")
            
    except Exception as e:
        print(f"V2路由测试失败: {e}")

def check_backend_process():
    """检查后端进程信息"""
    print("\n=== 后端进程检查 ===")
    
    try:
        # 尝试获取一些调试信息
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"后端版本: {health_data.get('version', '未知')}")
            print(f"环境: {health_data.get('environment', '未知')}")
            print(f"数据库状态: {health_data.get('database', '未知')}")
        
        # 检查是否有V2路由注册的迹象
        response = requests.get(f"{BASE_URL}/docs")
        print(f"API文档页面: {response.status_code}")
        
    except Exception as e:
        print(f"后端进程检查失败: {e}")

def main():
    """主诊断函数"""
    print("V2 API 404错误诊断工具")
    print("=" * 50)
    
    # 1. 后端状态检查
    if not test_backend_status():
        print("❌ 后端服务不可用")
        return
    
    # 2. API版本检查
    test_api_versions()
    
    # 3. V1路由测试
    test_v1_routes()
    
    # 4. V2路由测试
    test_v2_routes()
    
    # 5. 后端进程检查
    check_backend_process()
    
    print("\n" + "=" * 50)
    print("诊断总结:")
    print("如果V1路由正常但V2路由404，说明当前运行的是V1版本的后端")
    print("需要启动包含V2路由的后端版本")

if __name__ == "__main__":
    main()