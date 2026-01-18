#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
标准服务器启动脚本 - 确保每次都启动正确的服务器
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

def start_correct_server():
    """启动正确的服务器"""
    
    print("🚀 启动标准V2服务器")
    print("=" * 60)
    
    # 确保在正确的目录
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # 正确的服务器文件路径
    server_file = "sports-api/complete_server.py"
    
    if not os.path.exists(server_file):
        print(f"❌ 服务器文件不存在: {server_file}")
        return False
    
    print(f"📁 当前目录: {os.getcwd()}")
    print(f"🎯 启动服务器: {server_file}")
    print(f"🌐 端口: 8001")
    print(f"🔑 登录: admin / admin123")
    print("-" * 60)
    
    try:
        # 启动服务器
        cmd = [sys.executable, server_file]
        print(f"🔧 执行命令: {' '.join(cmd)}")
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        # 等待服务器启动
        print("⏳ 等待服务器启动...")
        time.sleep(3)
        
        # 检查服务器是否启动成功
        try:
            response = requests.get("http://localhost:8001/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ 服务器启动成功!")
                print(f"   状态: {health_data.get('status')}")
                print(f"   版本: {health_data.get('version')}")
                print(f"   URL: http://localhost:8001")
                print(f"   API文档: http://localhost:8001/docs")
                return True
            else:
                print(f"❌ 服务器健康检查失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 无法连接服务器: {str(e)}")
            return False
            
    except Exception as e:
        print(f"❌ 启动服务器失败: {str(e)}")
        return False

def check_server_status():
    """检查服务器状态"""
    
    print("🔍 检查服务器状态")
    print("=" * 40)
    
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ 服务器正在运行")
            print(f"   状态: {health_data.get('status')}")
            print(f"   版本: {health_data.get('version')}")
            print(f"   环境: {health_data.get('environment')}")
            return True
        else:
            print(f"❌ 服务器响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 服务器未运行: {str(e)}")
        return False

if __name__ == "__main__":
    print("🎯 标准服务器管理工具")
    print("=" * 60)
    
    # 首先检查是否已经有服务器在运行
    if check_server_status():
        print("\n💡 服务器已经在运行，无需重新启动")
        print("   如需重启，请先停止当前服务器")
    else:
        print("\n🚀 启动新的服务器实例...")
        success = start_correct_server()
        
        if success:
            print("\n🎉 服务器启动完成!")
            print("📋 可用功能:")
            print("   🔐 认证管理: /api/v2/auth/*")
            print("   🎓 学生管理: /api/v2/academic/students/*")
            print("   🏫 班级管理: /api/v2/academic/classes/*")
            print("   📅 学年管理: /api/v2/academic-year/*")
            print("   🏃 体测系统: /api/v2/sports/tests/*")
            print("   🏆 运动会: /api/v2/sports/meets/*")
            print("   📊 数据同步: /api/v2/sports/data-sync/*")
            print("   ⚙️  系统管理: /api/v2/admin/*")
            print("\n💡 提示: 服务器将在后台持续运行")
            print("   按 Ctrl+C 可以停止服务器")
        else:
            print("\n❌ 服务器启动失败")
            print("💡 请检查错误信息并重试")