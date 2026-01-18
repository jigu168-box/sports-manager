#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V1到V2迁移管理器
统一管理所有迁移工具和流程
"""

import os
import sys
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Any
import argparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MigrationManager:
    """迁移管理器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.tools_dir = self.project_root / "migration_tools"
        
        # 确保工具目录存在
        if not self.tools_dir.exists():
            logger.error(f"迁移工具目录不存在: {self.tools_dir}")
            sys.exit(1)
    
    def run_tool(self, tool_name: str, args: List[str] = None) -> int:
        """运行迁移工具"""
        tool_path = self.tools_dir / f"{tool_name}.py"
        
        if not tool_path.exists():
            logger.error(f"工具不存在: {tool_path}")
            return 1
        
        cmd = [sys.executable, str(tool_path)]
        if args:
            cmd.extend(args)
        
        logger.info(f"运行工具: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, cwd=self.project_root)
            return result.returncode
        except Exception as e:
            logger.error(f"运行工具失败: {e}")
            return 1
    
    def check_prerequisites(self) -> bool:
        """检查迁移前提条件"""
        logger.info("检查迁移前提条件...")
        
        # 检查Python依赖
        required_packages = ["requests", "psutil"]
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"缺少Python包: {', '.join(missing_packages)}")
            logger.info("请运行: pip install " + " ".join(missing_packages))
            return False
        
        # 检查后端服务
        try:
            import requests
            response = requests.get("http://localhost:8001/health", timeout=5)
            if response.status_code != 200:
                logger.error("后端服务不可用")
                return False
        except Exception:
            logger.error("无法连接到后端服务")
            return False
        
        logger.info("✅ 前提条件检查通过")
        return True
    
    def verify_system(self) -> bool:
        """验证系统状态"""
        logger.info("验证系统状态...")
        
        # 运行V2 API验证
        result = self.run_tool("test_v2_api_complete_verification")
        if result != 0:
            logger.error("V2 API验证失败")
            return False
        
        # 运行兼容性测试
        result = self.run_tool("test_migration_compatibility")
        if result != 0:
            logger.error("兼容性测试失败")
            return False
        
        logger.info("✅ 系统验证通过")
        return True
    
    def execute_migration(self, start_from: str = None, dry_run: bool = False) -> bool:
        """执行迁移"""
        logger.info("开始执行迁移...")
        
        args = []
        if start_from:
            args.extend(["--start-from", start_from])
        if dry_run:
            args.append("--dry-run")
        
        result = self.run_tool("execute_migration", args)
        return result == 0
    
    def check_status(self) -> bool:
        """检查迁移状态"""
        logger.info("检查迁移状态...")
        
        result = self.run_tool("migration_status_checker")
        return result == 0
    
    def rollback(self, emergency: bool = False) -> bool:
        """回滚迁移"""
        logger.info("执行迁移回滚...")
        
        action = "emergency" if emergency else "rollback"
        result = self.run_tool("migration_rollback", [action])
        return result == 0
    
    def start_monitoring(self) -> int:
        """启动监控"""
        logger.info("启动迁移监控...")
        return self.run_tool("migration_monitor")
    
    def create_backup(self, description: str = "手动备份") -> bool:
        """创建备份"""
        logger.info("创建系统备份...")
        
        result = self.run_tool("migration_rollback", ["backup", "--description", description])
        return result == 0
    
    def list_backups(self) -> bool:
        """列出备份"""
        result = self.run_tool("migration_rollback", ["list"])
        return result == 0
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
🚀 V1到V2迁移管理器

用法: python migration_manager.py <命令> [选项]

命令:
  check-prereq     检查迁移前提条件
  verify           验证系统状态（V2 API + 兼容性测试）
  migrate          执行完整迁移
  status           检查当前迁移状态
  rollback         回滚到V1
  emergency        紧急回滚
  monitor          启动迁移监控
  backup           创建系统备份
  list-backups     列出所有备份
  
迁移选项:
  --start-from STEP    从指定步骤开始迁移
  --dry-run           试运行，不实际执行
  
备份选项:
  --description DESC   备份描述
  
示例:
  # 完整迁移流程
  python migration_manager.py check-prereq
  python migration_manager.py verify
  python migration_manager.py backup --description "迁移前备份"
  python migration_manager.py migrate
  
  # 检查状态
  python migration_manager.py status
  
  # 紧急回滚
  python migration_manager.py emergency
  
  # 从特定步骤继续迁移
  python migration_manager.py migrate --start-from migrate_dashboard
  
  # 试运行迁移
  python migration_manager.py migrate --dry-run

工具说明:
  - 所有操作都有详细日志记录
  - 迁移过程可以中断和恢复
  - 支持自动回滚和手动回滚
  - 实时监控系统状态
  - 完整的备份和恢复机制
        """
        print(help_text)
    
    def interactive_mode(self):
        """交互模式"""
        print("🚀 V1到V2迁移管理器 - 交互模式")
        print("=" * 60)
        
        while True:
            print("\n可用操作:")
            print("1. 检查前提条件")
            print("2. 验证系统状态")
            print("3. 创建备份")
            print("4. 执行迁移")
            print("5. 检查迁移状态")
            print("6. 回滚到V1")
            print("7. 紧急回滚")
            print("8. 启动监控")
            print("9. 列出备份")
            print("0. 退出")
            
            try:
                choice = input("\n请选择操作 (0-9): ").strip()
                
                if choice == "0":
                    print("退出迁移管理器")
                    break
                elif choice == "1":
                    self.check_prerequisites()
                elif choice == "2":
                    self.verify_system()
                elif choice == "3":
                    desc = input("请输入备份描述 (可选): ").strip() or "交互模式备份"
                    self.create_backup(desc)
                elif choice == "4":
                    dry_run = input("是否试运行? (y/N): ").strip().lower() == 'y'
                    start_from = input("从哪个步骤开始? (可选): ").strip() or None
                    self.execute_migration(start_from, dry_run)
                elif choice == "5":
                    self.check_status()
                elif choice == "6":
                    confirm = input("确认回滚到V1? (y/N): ").strip().lower()
                    if confirm == 'y':
                        self.rollback(False)
                elif choice == "7":
                    confirm = input("确认紧急回滚? (y/N): ").strip().lower()
                    if confirm == 'y':
                        self.rollback(True)
                elif choice == "8":
                    print("启动监控（按Ctrl+C停止）...")
                    self.start_monitoring()
                elif choice == "9":
                    self.list_backups()
                else:
                    print("无效选择，请输入0-9")
                    
            except KeyboardInterrupt:
                print("\n\n操作被中断")
                break
            except Exception as e:
                logger.error(f"操作失败: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="V1到V2迁移管理器",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument("command", nargs="?", 
                       choices=["check-prereq", "verify", "migrate", "status", 
                               "rollback", "emergency", "monitor", "backup", 
                               "list-backups", "interactive"],
                       help="要执行的命令")
    
    parser.add_argument("--start-from", help="从指定步骤开始迁移")
    parser.add_argument("--dry-run", action="store_true", help="试运行，不实际执行")
    parser.add_argument("--description", default="手动备份", help="备份描述")
    
    args = parser.parse_args()
    
    manager = MigrationManager()
    
    if not args.command:
        manager.show_help()
        return 0
    
    if args.command == "interactive":
        manager.interactive_mode()
        return 0
    
    # 执行命令
    success = True
    
    if args.command == "check-prereq":
        success = manager.check_prerequisites()
    elif args.command == "verify":
        success = manager.verify_system()
    elif args.command == "migrate":
        success = manager.execute_migration(args.start_from, args.dry_run)
    elif args.command == "status":
        success = manager.check_status()
    elif args.command == "rollback":
        success = manager.rollback(False)
    elif args.command == "emergency":
        success = manager.rollback(True)
    elif args.command == "monitor":
        return manager.start_monitoring()
    elif args.command == "backup":
        success = manager.create_backup(args.description)
    elif args.command == "list-backups":
        success = manager.list_backups()
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())