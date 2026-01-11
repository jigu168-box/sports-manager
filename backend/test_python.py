print("Python环境测试")
print("如果你看到这条消息，说明Python正常工作")

import sys
print(f"Python版本: {sys.version}")

try:
    import fastapi
    print("✓ FastAPI 可用")
except ImportError:
    print("❌ FastAPI 未安装")

try:
    import uvicorn
    print("✓ Uvicorn 可用")
except ImportError:
    print("❌ Uvicorn 未安装")

print("测试完成")