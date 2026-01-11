#!/usr/bin/env python3
# 简化的启动脚本

import sys
import os

print("正在启动体育教学辅助系统后端...")
print(f"Python版本: {sys.version}")
print(f"工作目录: {os.getcwd()}")

try:
    # 尝试导入必要的模块
    import fastapi
    print("✓ FastAPI 已安装")
except ImportError:
    print("❌ FastAPI 未安装，正在安装...")
    os.system("python -m pip install fastapi uvicorn sqlalchemy pydantic python-jose passlib bcrypt")

try:
    import uvicorn
    print("✓ Uvicorn 已安装")
except ImportError:
    print("❌ Uvicorn 未安装")
    sys.exit(1)

# 启动服务器
print("正在启动服务器...")
print("API地址: http://localhost:8000")
print("API文档: http://localhost:8000/docs")
print("按 Ctrl+C 停止服务器")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )