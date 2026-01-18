"""
测试前端页面是否可访问
"""
import requests

# 测试前端页面
print("=== 测试前端页面访问 ===\n")
frontend_url = "http://localhost:5174"

try:
    response = requests.get(frontend_url, timeout=5)
    if response.status_code == 200:
        print(f"✓ 前端页面可访问: {frontend_url}")
        print(f"  状态码: {response.status_code}")
        print(f"  内容长度: {len(response.text)} 字节")
    else:
        print(f"✗ 前端页面返回异常状态码: {response.status_code}")
except Exception as e:
    print(f"✗ 无法访问前端页面: {e}")

# 测试后端API
print("\n=== 测试后端API访问 ===\n")
backend_url = "http://localhost:8000/health"

try:
    response = requests.get(backend_url, timeout=5)
    if response.status_code == 200:
        print(f"✓ 后端API可访问: {backend_url}")
        print(f"  响应: {response.json()}")
    else:
        print(f"✗ 后端API返回异常状态码: {response.status_code}")
except Exception as e:
    print(f"✗ 无法访问后端API: {e}")

print("\n=== 访问说明 ===")
print(f"前端地址: {frontend_url}")
print("登录信息: admin / admin123")
print("导航路径: 体测管理 -> 数据驾驶舱")
print("\n请在浏览器中访问前端地址，检查图表是否正常显示。")
