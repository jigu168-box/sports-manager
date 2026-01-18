import requests
import json

# 测试统计接口
url = "http://localhost:8000/api/sports/tests/statistics"

try:
    response = requests.get(url)
    print(f"状态码: {response.status_code}")
    print(f"响应内容:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"错误: {e}")
    print(f"响应文本: {response.text if 'response' in locals() else 'N/A'}")
