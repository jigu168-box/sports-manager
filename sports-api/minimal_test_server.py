#!/usr/bin/env python3
"""
最小化测试服务器
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root.parent))

from fastapi import FastAPI
import uvicorn

app = FastAPI(title="最小化测试API")

@app.get("/")
async def root():
    return {"message": "最小化测试API运行正常"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/api/v2/academic-year/health")
async def academic_year_health():
    return {"status": "healthy", "service": "academic_year"}

if __name__ == "__main__":
    print("🚀 启动最小化测试服务器...")
    uvicorn.run(
        "minimal_test_server:app",
        host="0.0.0.0",
        port=8002,
        reload=False
    )