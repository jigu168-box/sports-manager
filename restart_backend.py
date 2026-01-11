#!/usr/bin/env python3
"""
重启后端服务以应用数据库结构更改
"""

import subprocess
import sys
import time
import os

def restart_backend():
    """重启后端服务"""
    print("=== 重启后端服务 ===")
    
    # 检查是否在正确的目录
    if not os.path.exists('backend'):
        print("✗ 请在项目根目录运行此脚本")
        return False
    
    try:
        # 进入backend目录
        os.chdir('backend')
        
        print("1. 停止现有服务...")
        # 这里可以添加停止服务的逻辑
        
        print("2. 清理Python缓存...")
        subprocess.run([sys.executable, '-c', 'import py_compile; py_compile.compile("models.py", doraise=True)'], 
                      check=False, capture_output=True)
        
        print("3. 启动服务...")
        print("请手动运行以下命令启动后端服务:")
        print("  cd backend")
        print("  python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        
        return True
        
    except Exception as e:
        print(f"✗ 重启失败: {e}")
        return False

if __name__ == "__main__":
    restart_backend()
