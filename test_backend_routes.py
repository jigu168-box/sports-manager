#!/usr/bin/env python3
"""
测试后端路由加载情况
"""

import requests

# 测试配置
BASE_URL = "http://localhost:8001"

def test_backend_health():
    """测试后端健康状态"""
    print("=== 测试后端健康状态 ===")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"健康检查状态: {response.status_code}")
        if response.status_code == 200:
            print(f"健康检查响应: {response.json()}")
        else:
            print(f"健康检查失败: {response.text}")
    except Exception as e:
        print(f"健康检查连接失败: {e}")

def test_api_docs():
    """测试API文档端点"""
    print("\n=== 测试API文档 ===")
    
    try:
        response = requests.get(f"{BASE_URL}/docs")
        print(f"API文档状态: {response.status_code}")
    except Exception as e:
        print(f"API文档连接失败: {e}")

def test_openapi_spec():
    """测试OpenAPI规范"""
    print("\n=== 测试OpenAPI规范 ===")
    
    try:
        response = requests.get(f"{BASE_URL}/openapi.json")
        print(f"OpenAPI规范状态: {response.status_code}")
        
        if response.status_code == 200:
            openapi_spec = response.json()
            paths = openapi_spec.get('paths', {})
            
            # 查找V1和V2路由
            v1_paths = [path for path in paths.keys() if path.startswith('/api/v1')]
            v2_paths = [path for path in paths.keys() if path.startswith('/api/v2')]
            
            print(f"找到V1路由数量: {len(v1_paths)}")
            print("V1路由列表:")
            for path in sorted(v1_paths)[:10]:  # 只显示前10个
                print(f"  {path}")
            
            print(f"找到V2路由数量: {len(v2_paths)}")
            print("V2路由列表:")
            for path in sorted(v2_paths)[:10]:  # 只显示前10个
                print(f"  {path}")
                
            # 检查具体的登录端点
            v1_login = '/api/v1/auth/login'
            v2_login = '/api/v2/auth/login'
            
            print(f"\nV1登录端点存在: {v1_login in paths}")
            print(f"V2登录端点存在: {v2_login in paths}")
            
        else:
            print(f"获取OpenAPI规范失败: {response.text}")
    except Exception as e:
        print(f"OpenAPI规范连接失败: {e}")

def test_specific_endpoints():
    """测试具体端点"""
    print("\n=== 测试具体端点 ===")
    
    endpoints = [
        "/api/v1/auth/login",
        "/api/v2/auth/login",
        "/api/v1/students/",
        "/api/v2/academic/students/"
    ]
    
    for endpoint in endpoints:
        try:
            # 使用GET请求测试端点是否存在（即使方法不对，也不应该返回404）
            response = requests.get(f"{BASE_URL}{endpoint}")
            print(f"{endpoint}: {response.status_code}")
        except Exception as e:
            print(f"{endpoint}: 连接失败 - {e}")

def main():
    """主测试函数"""
    print("开始测试后端路由加载情况...")
    
    test_backend_health()
    test_api_docs()
    test_openapi_spec()
    test_specific_endpoints()
    
    print("\n=== 总结 ===")
    print("如果V1路由在OpenAPI规范中存在但返回404，可能的原因：")
    print("1. 路由导入有问题")
    print("2. 路由模块有语法错误")
    print("3. 依赖项缺失")
    print("4. 后端重启后没有正确加载")

if __name__ == "__main__":
    main()