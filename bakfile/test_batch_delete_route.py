#!/usr/bin/env python3
"""测试批量删除路由是否正确注册"""

import sys
sys.path.insert(0, 'sports-api')

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# 测试路由是否存在
print("测试批量删除路由...")
print("=" * 50)

# 尝试访问路由（不带认证，预期401或403）
response = client.delete(
    "/api/v2/sports/tests/records/batch",
    json={"test_ids": [1], "confirm": True}
)

print(f"状态码: {response.status_code}")
print(f"响应: {response.text[:200]}")

if response.status_code == 404:
    print("\n❌ 路由未找到！")
    print("\n检查所有DELETE路由:")
    for route in app.routes:
        if hasattr(route, 'methods') and 'DELETE' in route.methods:
            print(f"  - {route.path}")
else:
    print(f"\n✓ 路由存在（状态码: {response.status_code}）")
