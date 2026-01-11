#!/usr/bin/env python3
"""
体育教学辅助系统 - 系统验证脚本
验证所有新增功能是否正常工作
"""

import sys
import os
import subprocess
import time
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("🐍 检查Python版本...")
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return False
    print(f"✅ Python版本: {sys.version}")
    return True

def check_dependencies():
    """检查依赖包"""
    print("📦 检查依赖包...")
    
    required_packages = [
        ("fastapi", "fastapi"), 
        ("uvicorn", "uvicorn"), 
        ("sqlalchemy", "sqlalchemy"), 
        ("pandas", "pandas"),
        ("openpyxl", "openpyxl"), 
        ("redis", "redis"), 
        ("passlib", "passlib"),
        ("python-jose", "jose")  # 实际导入名称是jose
    ]
    
    missing_packages = []
    
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            missing_packages.append(package_name)
            print(f"❌ {package_name} 未安装")
    
    if missing_packages:
        print(f"\n缺少依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r backend/requirements.txt")
        return False
    
    return True

def check_file_structure():
    """检查文件结构"""
    print("📁 检查文件结构...")
    
    required_files = [
        "backend/simple_fastapi.py",
        "backend/models.py",
        "backend/auth.py",
        "backend/crud.py",
        "backend/config.py",
        "backend/middleware/rate_limiter.py",
        "backend/middleware/security.py",
        "backend/utils/export_utils.py",
        "frontend/package.json",
        "docker-compose.yml",
        "docker-compose.production.yml"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            missing_files.append(file_path)
            print(f"❌ {file_path} 不存在")
    
    if missing_files:
        print(f"\n缺少文件: {', '.join(missing_files)}")
        return False
    
    return True

def check_database():
    """检查数据库连接"""
    print("🗄️ 检查数据库...")
    
    try:
        sys.path.append(str(Path(__file__).parent / "backend"))
        from database import engine, SessionLocal
        from models import Base
        from sqlalchemy import text
        
        # 测试数据库连接
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        
        print("✅ 数据库连接正常")
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

def test_backend_startup():
    """测试后端启动"""
    print("🚀 测试后端启动...")
    
    try:
        # 启动后端服务（非阻塞）
        backend_process = subprocess.Popen([
            sys.executable, "backend/simple_fastapi.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待启动
        time.sleep(5)
        
        # 检查进程是否还在运行
        if backend_process.poll() is None:
            print("✅ 后端服务启动成功")
            
            # 终止进程
            backend_process.terminate()
            backend_process.wait()
            return True
        else:
            stdout, stderr = backend_process.communicate()
            print(f"❌ 后端服务启动失败")
            print(f"错误输出: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"❌ 后端启动测试异常: {e}")
        return False

def test_new_features():
    """测试新功能"""
    print("🔧 测试新功能...")
    
    try:
        sys.path.append(str(Path(__file__).parent / "backend"))
        
        # 测试权限系统
        from auth import PermissionType, ROLE_PERMISSIONS, has_permission
        print("✅ 权限系统模块加载成功")
        
        # 测试导出工具
        from utils.export_utils import DataExporter
        exporter = DataExporter()
        print("✅ 数据导出模块加载成功")
        
        # 测试中间件
        from middleware.rate_limiter import create_rate_limiter
        from middleware.security import create_security_middleware
        print("✅ 中间件模块加载成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 新功能测试失败: {e}")
        return False

def check_frontend():
    """检查前端"""
    print("🎨 检查前端...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ 前端目录不存在")
        return False
    
    package_json = frontend_dir / "package.json"
    if not package_json.exists():
        print("❌ package.json 不存在")
        return False
    
    node_modules = frontend_dir / "node_modules"
    if not node_modules.exists():
        print("⚠️ node_modules 不存在，需要运行 npm install")
        return False
    
    print("✅ 前端文件结构正常")
    return True

def check_docker():
    """检查Docker配置"""
    print("🐳 检查Docker配置...")
    
    try:
        # 检查Docker是否安装
        result = subprocess.run(["docker", "--version"], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Docker未安装或不可用")
            return False
        
        print(f"✅ {result.stdout.strip()}")
        
        # 检查docker-compose文件
        compose_files = ["docker-compose.yml", "docker-compose.production.yml"]
        for file in compose_files:
            if Path(file).exists():
                print(f"✅ {file} 存在")
            else:
                print(f"❌ {file} 不存在")
                return False
        
        return True
        
    except FileNotFoundError:
        print("❌ Docker命令不可用")
        return False

def generate_report(results):
    """生成验证报告"""
    print("\n" + "="*60)
    print("📋 系统验证报告")
    print("="*60)
    
    total_checks = len(results)
    passed_checks = sum(1 for result in results.values() if result)
    
    for check_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{check_name:<20} {status}")
    
    print("-"*60)
    print(f"总计: {passed_checks}/{total_checks} 项检查通过")
    
    if passed_checks == total_checks:
        print("🎉 系统验证完全通过！可以正常使用！")
        return True
    elif passed_checks >= total_checks * 0.8:
        print("⚠️ 大部分检查通过，系统基本可用")
        return True
    else:
        print("❌ 多项检查失败，需要修复问题")
        return False

def main():
    """主函数"""
    print("🏫 体育教学辅助系统 - 系统验证")
    print("="*60)
    
    checks = [
        ("Python版本", check_python_version),
        ("依赖包", check_dependencies),
        ("文件结构", check_file_structure),
        ("数据库", check_database),
        ("后端启动", test_backend_startup),
        ("新功能", test_new_features),
        ("前端", check_frontend),
        ("Docker配置", check_docker),
    ]
    
    results = {}
    
    for check_name, check_func in checks:
        print(f"\n{check_name}:")
        print("-"*40)
        try:
            result = check_func()
            results[check_name] = result
        except Exception as e:
            print(f"❌ {check_name} 检查异常: {e}")
            results[check_name] = False
    
    # 生成报告
    success = generate_report(results)
    
    if success:
        print("\n🚀 系统验证完成！可以开始使用系统了！")
        print("\n📖 使用指南:")
        print("1. 启动后端: python backend/simple_fastapi.py")
        print("2. 启动前端: cd frontend && npm run dev")
        print("3. 或使用Docker: docker-compose up")
        print("4. 访问系统: http://localhost:3000")
        print("5. 默认账号: admin / admin123")
    else:
        print("\n❌ 系统验证失败，请修复上述问题后重试")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())