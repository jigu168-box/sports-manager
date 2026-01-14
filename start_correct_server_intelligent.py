#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能服务器启动器 - 确保每次都启动正确的服务器
解决用户反馈的"每次都会启动不同的错误路由"问题
"""

import json
import os
import sys
import subprocess
import time
import requests
from pathlib import Path
from datetime import datetime

class IntelligentServerStarter:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config_file = self.project_root / ".kiro" / "settings" / "server_config.json"
        self.config = self.load_config()
        self.server_process = None
    
    def load_config(self):
        """加载服务器配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    print(f"✅ 配置文件加载成功: {self.config_file}")
                    return config
            else:
                print(f"⚠️  配置文件不存在，创建默认配置: {self.config_file}")
                return self.create_default_config()
        except Exception as e:
            print(f"❌ 加载配置失败: {str(e)}")
            return self.create_default_config()
    
    def create_default_config(self):
        """创建默认配置"""
        default_config = {
            "server": {
                "correct_path": "sports-api/complete_server.py",
                "port": 8001,
                "api_version": "v2",
                "description": "完整版V2服务器 - 仅包含V2 API，清理V1路由"
            },
            "incorrect_paths": [
                "sports-api/main.py",
                "sports-api/complete_server_v2_only.py", 
                "sports-api/simple_fastapi_fixed.py",
                "sports-api/debug_server.py",
                "sports-api/stable_server.py",
                "backend/complete_server.py",  # 旧路径
                "backend/main.py"  # 旧路径
            ],
            "startup_command": "python sports-api/complete_server.py",
            "health_check_url": "http://localhost:8001/health",
            "api_docs_url": "http://localhost:8001/docs",
            "login_credentials": {
                "username": "admin",
                "password": "admin123"
            },
            "database": "sports_teaching.db",
            "last_updated": datetime.now().isoformat()
        }
        
        # 确保目录存在
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 保存配置
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        return default_config
    
    def validate_server_file(self):
        """验证服务器文件是否存在且正确"""
        correct_path = self.config["server"]["correct_path"]
        server_file = self.project_root / correct_path
        
        if not server_file.exists():
            print(f"❌ 正确的服务器文件不存在: {server_file}")
            
            # 检查是否存在错误的路径
            for incorrect_path in self.config.get("incorrect_paths", []):
                incorrect_file = self.project_root / incorrect_path
                if incorrect_file.exists():
                    print(f"⚠️  发现错误的服务器文件: {incorrect_file}")
            
            return False
        
        print(f"✅ 正确的服务器文件存在: {server_file}")
        return True
    
    def check_server_running(self):
        """检查服务器是否正在运行"""
        try:
            health_url = self.config.get("health_check_url", "http://localhost:8001/health")
            response = requests.get(health_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # 验证是否是正确的服务器
                if data.get("test_marker") == "V2_SERVER_RUNNING":
                    return True, data
                else:
                    print("⚠️  检测到服务器运行，但可能不是正确的版本")
                    return False, data
            else:
                return False, None
        except Exception:
            return False, None
    
    def stop_incorrect_servers(self):
        """停止可能运行的错误服务器"""
        print("🔍 检查并停止可能的错误服务器...")
        
        # 检查常见的错误端口
        error_ports = [8000, 8002, 5000, 3000]
        for port in error_ports:
            try:
                response = requests.get(f"http://localhost:{port}/health", timeout=2)
                if response.status_code == 200:
                    print(f"⚠️  发现端口 {port} 上运行的服务器，可能需要手动停止")
            except:
                pass
    
    def start_server(self):
        """启动正确的服务器"""
        print("🚀 智能服务器启动器")
        print("=" * 60)
        print(f"📅 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📁 项目目录: {self.project_root}")
        
        # 验证服务器文件
        if not self.validate_server_file():
            print("❌ 服务器文件验证失败，无法启动")
            return False
        
        # 检查是否已经运行正确的服务器
        is_running, health_data = self.check_server_running()
        if is_running:
            print("✅ 正确的服务器已经在运行")
            print(f"   状态: {health_data.get('status', 'unknown')}")
            print(f"   版本: {health_data.get('version', 'unknown')}")
            print(f"   服务器文件: {health_data.get('server_file', 'unknown')}")
            print(f"   URL: {self.config.get('health_check_url', 'http://localhost:8001')}")
            print(f"   API文档: {self.config.get('api_docs_url', 'http://localhost:8001/docs')}")
            return True
        
        # 停止错误的服务器
        self.stop_incorrect_servers()
        
        # 获取正确的服务器配置
        server_path = self.config["server"]["correct_path"]
        port = self.config["server"]["port"]
        
        print(f"🎯 正确的服务器文件: {server_path}")
        print(f"🌐 端口: {port}")
        print(f"🔑 登录信息: {self.config['login_credentials']['username']} / {self.config['login_credentials']['password']}")
        
        print("-" * 60)
        print("🔧 启动服务器...")
        
        try:
            # 切换到项目根目录
            os.chdir(self.project_root)
            
            # 启动服务器
            cmd = self.config["startup_command"].split()
            print(f"📋 执行命令: {' '.join(cmd)}")
            
            # 使用subprocess启动服务器
            self.server_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                cwd=self.project_root
            )
            
            # 等待服务器启动
            print("⏳ 等待服务器启动...")
            for i in range(15):  # 最多等待15秒
                time.sleep(1)
                is_running, health_data = self.check_server_running()
                if is_running:
                    print("✅ 服务器启动成功!")
                    self.print_server_info(health_data)
                    return True
                print(f"   等待中... ({i+1}/15)")
            
            print("❌ 服务器启动超时")
            return False
            
        except Exception as e:
            print(f"❌ 启动服务器失败: {str(e)}")
            return False
    
    def print_server_info(self, health_data):
        """打印服务器信息"""
        print("=" * 60)
        print("🎉 服务器启动成功!")
        print("=" * 60)
        print(f"📊 服务器状态: {health_data.get('status')}")
        print(f"🏷️  版本: {health_data.get('version')}")
        print(f"📄 服务器文件: {health_data.get('server_file')}")
        print(f"🔗 健康检查: {self.config.get('health_check_url')}")
        print(f"📚 API文档: {self.config.get('api_docs_url')}")
        print(f"🔑 登录信息:")
        print(f"   用户名: {self.config['login_credentials']['username']}")
        print(f"   密码: {self.config['login_credentials']['password']}")
        print("")
        print("📋 可用API (仅V2):")
        print("  🔐 认证管理: /api/v2/auth/*")
        print("  🎓 学生管理: /api/v2/academic/students/*")
        print("  🏫 班级管理: /api/v2/academic/classes/*")
        print("  📅 学年管理: /api/v2/academic-year/*")
        print("  🏃 体测系统: /api/v2/sports/tests/*")
        print("  🏆 运动会: /api/v2/sports/meets/*")
        print("  📊 数据同步: /api/v2/sports/data-sync/*")
        print("  ⚙️  系统管理: /api/v2/admin/*")
        print("")
        print("💡 提示: 下次直接运行此脚本即可自动启动正确的服务器")
        print("按 Ctrl+C 停止服务器")
        print("=" * 60)
    
    def get_server_info(self):
        """获取服务器信息"""
        return {
            "correct_path": self.config["server"]["correct_path"],
            "port": self.config["server"]["port"],
            "api_version": self.config["server"]["api_version"],
            "health_url": self.config.get("health_check_url"),
            "docs_url": self.config.get("api_docs_url"),
            "credentials": self.config.get("login_credentials"),
            "incorrect_paths": self.config.get("incorrect_paths", [])
        }
    
    def run_interactive_mode(self):
        """运行交互模式"""
        while True:
            try:
                print("\n" + "=" * 60)
                print("🎯 智能服务器管理器 - 交互模式")
                print("=" * 60)
                print("1. 启动服务器")
                print("2. 检查服务器状态")
                print("3. 显示配置信息")
                print("4. 更新配置")
                print("5. 退出")
                print("-" * 60)
                
                choice = input("请选择操作 (1-5): ").strip()
                
                if choice == "1":
                    self.start_server()
                elif choice == "2":
                    is_running, health_data = self.check_server_running()
                    if is_running:
                        print("✅ 服务器正在运行")
                        self.print_server_info(health_data)
                    else:
                        print("❌ 服务器未运行")
                elif choice == "3":
                    info = self.get_server_info()
                    print(f"📋 当前配置:")
                    print(f"   正确路径: {info['correct_path']}")
                    print(f"   端口: {info['port']}")
                    print(f"   API版本: {info['api_version']}")
                    print(f"   登录: {info['credentials']['username']} / {info['credentials']['password']}")
                    print(f"   错误路径: {', '.join(info['incorrect_paths'])}")
                elif choice == "4":
                    print("⚠️  配置更新功能待实现")
                elif choice == "5":
                    print("👋 再见!")
                    break
                else:
                    print("❌ 无效选择，请重试")
                    
            except KeyboardInterrupt:
                print("\n👋 用户中断，退出程序")
                break
            except Exception as e:
                print(f"❌ 发生错误: {str(e)}")

def main():
    """主函数"""
    starter = IntelligentServerStarter()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "--interactive" or sys.argv[1] == "-i":
            starter.run_interactive_mode()
            return
        elif sys.argv[1] == "--info":
            info = starter.get_server_info()
            print("📋 服务器配置信息:")
            print(f"   正确路径: {info['correct_path']}")
            print(f"   端口: {info['port']}")
            print(f"   API版本: {info['api_version']}")
            print(f"   健康检查: {info['health_url']}")
            print(f"   API文档: {info['docs_url']}")
            print(f"   登录: {info['credentials']['username']} / {info['credentials']['password']}")
            return
    
    # 默认启动服务器
    success = starter.start_server()
    
    if success:
        print("\n🎉 服务器管理完成!")
        print("💡 使用 --interactive 参数进入交互模式")
        print("💡 使用 --info 参数查看配置信息")
    else:
        print("\n❌ 服务器启动失败")
        print("💡 请检查配置文件和服务器文件是否正确")
        print("💡 使用 --interactive 参数进入交互模式进行诊断")

if __name__ == "__main__":
    main()