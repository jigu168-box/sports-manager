#!/usr/bin/env python3
"""
在8002端口启动后端服务
"""

import os
import sys
from pathlib import Path

# 添加backend路径
backend_path = Path(__file__).parent / "sports-api"
sys.path.insert(0, str(backend_path))

# 设置端口环境变量
os.environ["PORT"] = "8002"

# 导入并启动服务器
if __name__ == "__main__":
    import uvicorn
    from backend.complete_server import app
    
    print("🚀 启动后端服务在端口8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)