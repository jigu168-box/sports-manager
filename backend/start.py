#!/usr/bin/env python3
# 体育教学辅助网站 - 启动脚本

import sys
import os
import subprocess
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("错误: 需要Python 3.8或更高版本")
        sys.exit(1)
    print(f"✓ Python版本: {sys.version}")

def install_dependencies():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ 依赖包安装完成")
    except subprocess.CalledProcessError as e:
        print(f"错误: 依赖包安装失败: {e}")
        sys.exit(1)

def init_database():
    """初始化数据库"""
    print("正在初始化数据库...")
    try:
        from init_db import init_database
        init_database()
        print("✓ 数据库初始化完成")
    except Exception as e:
        print(f"错误: 数据库初始化失败: {e}")
        sys.exit(1)

def start_server():
    """启动服务器"""
    print("正在启动服务器...")
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except Exception as e:
        print(f"错误: 服务器启动失败: {e}")
        sys.exit(1)

def main():
    """主函数"""
    print("=" * 60)
    print("🚀 体育教学辅助网站后端启动脚本")
    print("=" * 60)
    
    # 检查Python版本
    check_python_version()
    
    # 检查是否需要安装依赖
    if not Path("venv").exists() and not Path(".venv").exists():
        print("建议创建虚拟环境:")
        print("  python -m venv venv")
        print("  source venv/bin/activate  # Linux/Mac")
        print("  venv\\Scripts\\activate     # Windows")
        print()
    
    # 安装依赖
    install_dependencies()
    
    # 初始化数据库
    init_database()
    
    # 启动服务器
    print("=" * 60)
    print("🎉 启动完成!")
    print("API文档: http://localhost:8000/docs")
    print("健康检查: http://localhost:8000/health")
    print("=" * 60)
    start_server()

if __name__ == "__main__":
    main()