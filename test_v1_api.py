#!/usr/bin/env python3
"""
测试V1 API是否可用
"""

import requests
import json

def test_v1_api():
    """测试V1 API端点"""
    base_url = "http://localhost:8001"
    
    print("🔧 测试V1 API可用性...")
    print("=" * 50)
    
    # 测试端点列表
    endpoints = [
        "/health",
        "/api/v1/students/?page=1&page_size=1",
        "/api/v1/classes/",
        "/api/v1/auth/users?page=1&page_size=1"
    ]
    
    for endpoint in endpoints:
        url = f"{base_url}{endpoint}"
        try:
            print(f"\n🔍 测试: {endpoint}")
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ 成功: {response.status_code}")
                data = response.json()
                if isinstance(data, dict) and 'total' in data:
                    print(f"📊 数据: 总数 {data.get('total', 0)}")
            else:
                print(f"❌ 失败: {response.status_code}")
                print(f"📝 响应: {response.text[:200]}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ 连接失败: 无法连接到 {url}")
        except requests.exceptions.Timeout:
            print(f"❌ 超时: {url}")
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🏁 V1 API测试完成")

if __name__ == "__main__":
    test_v1_api()