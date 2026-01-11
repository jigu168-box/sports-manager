#!/usr/bin/env python3
"""
快速系统测试
"""

import sys
import time
import subprocess
from pathlib import Path

def test_backend_import():
    """测试后端模块导入"""
    print("🔍 测试后端模块导入...")
    
    sys.path.append(str(Path(__file__).parent / "backend"))
    
    try:
        from simple_fastapi import app
        print("✅ FastAPI应用导入成功")
        return True
    except Exception as e:
        print(f"❌ FastAPI应用导入失败: {e}")
        return False

def test_key_modules():
    """测试关键模块"""
    print("🔧 测试关键模块...")
    
    sys.path.append(str(Path(__file__).parent / "backend"))
    
    modules = [
        ("models", "数据模型"),
        ("auth", "认证模块"),
        ("crud", "数据操作"),
        ("config", "配置模块"),
        ("middleware.rate_limiter", "限流中间件"),
        ("middleware.security", "安全中间件"),
        ("utils.export_utils", "导出工具")
    ]
    
    success_count = 0
    
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"✅ {description}")
            success_count += 1
        except Exception as e:
            print(f"❌ {description}: {e}")
    
    return success_count == len(modules)

def test_dependencies():
    """测试依赖包"""
    print("📦 测试依赖包...")
    
    dependencies = [
        ("fastapi", "FastAPI"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pandas", "Pandas"),
        ("redis", "Redis"),
        ("jose", "Python-JOSE"),
        ("passlib", "Passlib")
    ]
    
    success_count = 0
    
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"✅ {name}")
            success_count += 1
        except ImportError:
            print(f"❌ {name} 未安装")
    
    return success_count == len(dependencies)

def main():
    """主函数"""
    print("🏫 体育教学辅助系统 - 快速测试")
    print("=" * 50)
    
    tests = [
        ("依赖包", test_dependencies),
        ("关键模块", test_key_modules),
        ("后端导入", test_backend_import),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 30)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"📋 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统准备就绪！")
        print("\n🚀 启动系统:")
        print("   python backend/simple_fastapi.py")
        return True
    else:
        print("⚠️ 部分测试失败，请检查问题")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)