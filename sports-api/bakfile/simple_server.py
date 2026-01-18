#!/usr/bin/env python3
"""
简化的FastAPI服务器 - 避免导入问题
"""

import os
import sys
from pathlib import Path

# 设置工作目录和路径
os.chdir(Path(__file__).parent)
sys.path.insert(0, str(Path(__file__).parent))

# 启动服务器
if __name__ == "__main__":
    import uvicorn
    
    # 直接启动，使用字符串导入避免模块加载问题
    uvicorn.run(
        "simple_fastapi:app",
        host="0.0.0.0", 
        port=8001,
        reload=False,
        log_level="info",
        access_log=True
    )