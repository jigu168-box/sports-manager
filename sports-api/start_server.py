#!/usr/bin/env python3
"""
简化的服务器启动脚本
"""

import os
import sys
from pathlib import Path

# 设置工作目录
os.chdir(Path(__file__).parent)

# 添加路径
sys.path.insert(0, str(Path(__file__).parent))

# 清理可能的重复导入
if 'models' in sys.modules:
    del sys.modules['models']
if 'database' in sys.modules:
    del sys.modules['database']

try:
    # 导入并启动服务器
    import uvicorn
    
    # 直接启动，不导入整个模块
    uvicorn.run(
        "simple_fastapi:app",
        host="0.0.0.0",
        port=8001,
        reload=False,  # 禁用reload避免重复导入
        log_level="info"
    )
    
except Exception as e:
    print(f"启动失败: {e}")
    import traceback
    traceback.print_exc()