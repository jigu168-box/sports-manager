#!/usr/bin/env python3
"""
开发服务器启动脚本
包含开发模式特性：自动重载、详细日志、调试信息
"""

import os
import sys
import uvicorn
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
backend_path = project_root / "sports-api"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(backend_path))

def start_dev_server():
    """启动开发服务器"""
    print("🚀 启动体育教学辅助系统 - 开发服务器")
    print("=" * 50)
    print("📋 开发模式特性:")
    print("   ✅ 自动重载 (文件变更时自动重启)")
    print("   ✅ 详细日志输出")
    print("   ✅ 调试信息显示")
    print("   ✅ CORS允许所有来源")
    print("   ✅ API文档可访问")
    print()
    print("📍 服务地址:")
    print("   🌐 API服务: http://localhost:8001")
    print("   📚 API文档: http://localhost:8001/docs")
    print("   🔍 交互式文档: http://localhost:8001/redoc")
    print()
    print("🔧 开发工具:")
    print("   📝 日志级别: DEBUG")
    print("   🔄 自动重载: 启用")
    print("   🐛 调试模式: 启用")
    print()
    print("⚡ 启动中...")
    print("=" * 50)
    
    # 设置环境变量
    os.environ["ENVIRONMENT"] = "development"
    os.environ["DEBUG"] = "true"
    
    try:
        # 启动开发服务器
        uvicorn.run(
            "backend.complete_server:app",  # 使用导入字符串
            host="0.0.0.0",
            port=8001,
            reload=True,  # 自动重载
            reload_dirs=[str(backend_path)],  # 监控backend目录
            log_level="debug",  # 详细日志
            access_log=True,  # 访问日志
            use_colors=True,  # 彩色日志
            reload_excludes=[  # 排除不需要监控的文件
                "*.pyc",
                "*.pyo", 
                "*.pyd",
                "__pycache__",
                ".git",
                ".pytest_cache",
                "*.db",
                "*.log"
            ]
        )
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        print("💡 请确保所有依赖已安装:")
        print("   pip install fastapi uvicorn sqlalchemy")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_dev_server()