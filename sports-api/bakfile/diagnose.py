#!/usr/bin/env python3
# 后端环境诊断脚本

import sys
import os
import subprocess

def print_section(title):
    print("\n" + "="*50)
    print(f" {title}")
    print("="*50)

def check_python():
    print_section("Python 环境检查")
    print(f"Python 版本: {sys.version}")
    print(f"Python 路径: {sys.executable}")
    print(f"当前工作目录: {os.getcwd()}")
    
def check_pip():
    print_section("Pip 检查")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✓ Pip 可用: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ Pip 错误: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Pip 检查失败: {e}")
        return False

def check_packages():
    print_section("依赖包检查")
    packages = ['fastapi', 'uvicorn', 'sqlalchemy', 'pydantic', 'python-jose', 'passlib']
    
    for package in packages:
        try:
            __import__(package)
            print(f"✓ {package} 已安装")
        except ImportError:
            print(f"❌ {package} 未安装")

def install_packages():
    print_section("安装依赖包")
    packages = ['fastapi', 'uvicorn[standard]', 'sqlalchemy', 'pydantic', 'python-jose[cryptography]', 'passlib[bcrypt]']
    
    for package in packages:
        print(f"正在安装 {package}...")
        try:
            result = subprocess.run([sys.executable, "-m", "pip", "install", package], 
                                  capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                print(f"✓ {package} 安装成功")
            else:
                print(f"❌ {package} 安装失败: {result.stderr}")
        except Exception as e:
            print(f"❌ {package} 安装异常: {e}")

def test_fastapi():
    print_section("FastAPI 测试")
    try:
        from fastapi import FastAPI
        import uvicorn
        print("✓ FastAPI 和 Uvicorn 导入成功")
        
        # 创建测试应用
        app = FastAPI()
        
        @app.get("/")
        def read_root():
            return {"message": "Hello World"}
            
        print("✓ FastAPI 应用创建成功")
        return True
    except Exception as e:
        print(f"❌ FastAPI 测试失败: {e}")
        return False

def main():
    print("体育教学辅助系统后端环境诊断")
    
    check_python()
    
    if check_pip():
        check_packages()
        
        # 询问是否安装缺失的包
        print("\n是否要安装缺失的依赖包？")
        install_packages()
        
        # 重新检查
        print_section("重新检查依赖包")
        check_packages()
        
        # 测试FastAPI
        if test_fastapi():
            print_section("诊断完成")
            print("✓ 环境检查通过，可以尝试启动服务器")
        else:
            print_section("诊断完成")
            print("❌ 环境存在问题，需要手动解决")
    else:
        print("❌ Pip 不可用，无法继续")

if __name__ == "__main__":
    main()