#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动化文件夹重命名工具 - 安全批量替换所有硬编码路径引用
"""

import os
import re
import shutil
import json
from pathlib import Path
from datetime import datetime
import subprocess
import sys

class AutomatedFolderRenamer:
    def __init__(self):
        self.project_root = Path(".")
        self.backup_dir = None
        self.rename_mapping = {}
        self.processed_files = []
        self.failed_files = []
        
    def create_backup(self):
        """创建完整项目备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.backup_dir = Path(f"project_backup_before_rename_{timestamp}")
        
        print(f"📦 创建项目备份: {self.backup_dir}")
        print("⏳ 这可能需要几分钟...")
        
        try:
            # 排除不需要备份的目录
            exclude_dirs = {
                '__pycache__', 'node_modules', '.git', '.pytest_cache',
                'logs', 'exports', 'uploads', '.vscode', 'venv',
                'migration_backups', 'final_backup_20260113_134022'
            }
            
            self.backup_dir.mkdir(exist_ok=True)
            
            for item in self.project_root.iterdir():
                if item.name not in exclude_dirs and item.name != self.backup_dir.name:
                    if item.is_dir():
                        shutil.copytree(item, self.backup_dir / item.name, 
                                      ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'node_modules'))
                    else:
                        shutil.copy2(item, self.backup_dir / item.name)
            
            print(f"✅ 备份完成: {self.backup_dir}")
            return True
            
        except Exception as e:
            print(f"❌ 备份失败: {str(e)}")
            return False
    
    def set_rename_mapping(self, old_backend, new_backend, old_frontend, new_frontend):
        """设置重命名映射"""
        self.rename_mapping = {
            'sports-api': {
                'old': old_backend,
                'new': new_backend
            },
            'sports-web': {
                'old': old_frontend,
                'new': new_frontend
            }
        }
        
        print(f"📋 重命名映射:")
        print(f"   {old_backend} → {new_backend}")
        print(f"   {old_frontend} → {new_frontend}")
    
    def get_replacement_patterns(self):
        """获取所有需要替换的模式"""
        patterns = []
        
        for folder_type, mapping in self.rename_mapping.items():
            old_name = mapping['old']
            new_name = mapping['new']
            
            # 各种路径格式的替换模式
            patterns.extend([
                # 正斜杠路径
                (f'{old_name}/', f'{new_name}/'),
                # 反斜杠路径
                (f'{old_name}\\\\', f'{new_name}\\\\'),
                # 双引号包围
                (f'"{old_name}"', f'"{new_name}"'),
                # 单引号包围
                (f"'{old_name}'", f"'{new_name}'"),
                # 点号分隔
                (f'{old_name}.', f'{new_name}.'),
                # import语句
                (f'from {old_name}', f'from {new_name}'),
                (f'import {old_name}', f'import {new_name}'),
                # 配置文件中的路径
                (f'/{old_name}/', f'/{new_name}/'),
                # Windows路径
                (f'{old_name}\\\\', f'{new_name}\\\\'),
            ])
        
        return patterns
    
    def replace_in_file(self, file_path, patterns):
        """在单个文件中进行替换"""
        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            original_content = content
            replacements_made = 0
            
            # 应用所有替换模式
            for old_pattern, new_pattern in patterns:
                if old_pattern in content:
                    content = content.replace(old_pattern, new_pattern)
                    replacements_made += content.count(new_pattern) - original_content.count(new_pattern)
            
            # 如果有替换，写回文件
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                self.processed_files.append({
                    'file': str(file_path),
                    'replacements': replacements_made
                })
                
                return True
            
            return False
            
        except Exception as e:
            self.failed_files.append({
                'file': str(file_path),
                'error': str(e)
            })
            return False
    
    def process_all_files(self):
        """处理所有文件"""
        print("🔄 开始批量替换路径引用...")
        print("=" * 60)
        
        patterns = self.get_replacement_patterns()
        
        # 需要处理的文件类型
        file_extensions = ['.py', '.js', '.jsx', '.json', '.md', '.bat', '.sh', '.yml', '.yaml', '.env']
        
        # 排除的目录
        exclude_dirs = {
            '__pycache__', 'node_modules', '.git', '.pytest_cache',
            'logs', 'exports', 'uploads', '.vscode', 'venv',
            'migration_backups', 'final_backup_20260113_134022',
            self.backup_dir.name if self.backup_dir else None
        }
        
        processed_count = 0
        total_replacements = 0
        
        for root, dirs, files in os.walk(self.project_root):
            # 排除不需要的目录
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                
                # 只处理指定类型的文件
                if file_path.suffix.lower() in file_extensions:
                    if self.replace_in_file(file_path, patterns):
                        processed_count += 1
                        
                        # 显示进度
                        if processed_count % 10 == 0:
                            print(f"   已处理 {processed_count} 个文件...")
        
        # 统计总替换次数
        total_replacements = sum(item['replacements'] for item in self.processed_files)
        
        print(f"\n📊 批量替换完成:")
        print(f"   ✅ 成功处理: {len(self.processed_files)} 个文件")
        print(f"   ❌ 失败: {len(self.failed_files)} 个文件")
        print(f"   🔄 总替换次数: {total_replacements} 处")
        
        return len(self.processed_files) > 0
    
    def rename_folders(self):
        """重命名实际的文件夹"""
        print("\n📁 重命名文件夹...")
        
        renamed_folders = []
        
        for folder_type, mapping in self.rename_mapping.items():
            old_name = mapping['old']
            new_name = mapping['new']
            
            old_path = Path(old_name)
            new_path = Path(new_name)
            
            if old_path.exists():
                try:
                    # 重命名文件夹
                    old_path.rename(new_path)
                    renamed_folders.append(f"{old_name} → {new_name}")
                    print(f"   ✅ {old_name} → {new_name}")
                    
                except Exception as e:
                    print(f"   ❌ 重命名失败 {old_name}: {str(e)}")
                    return False
            else:
                print(f"   ⚠️  文件夹不存在: {old_name}")
        
        return len(renamed_folders) > 0
    
    def update_config_files(self):
        """更新关键配置文件"""
        print("\n⚙️  更新配置文件...")
        
        # 更新服务器配置
        config_file = Path(".kiro/settings/server_config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 更新服务器路径
                old_backend = self.rename_mapping['sports-api']['old']
                new_backend = self.rename_mapping['sports-api']['new']
                
                if 'server' in config and 'correct_path' in config['server']:
                    config['server']['correct_path'] = config['server']['correct_path'].replace(
                        f"{old_backend}/", f"{new_backend}/"
                    )
                
                if 'startup_command' in config:
                    config['startup_command'] = config['startup_command'].replace(
                        f"{old_backend}/", f"{new_backend}/"
                    )
                
                config['last_updated'] = datetime.now().isoformat()
                
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                
                print(f"   ✅ 更新服务器配置: {config_file}")
                
            except Exception as e:
                print(f"   ❌ 更新配置失败: {str(e)}")
    
    def verify_rename_success(self):
        """验证重命名是否成功"""
        print("\n🔍 验证重命名结果...")
        
        # 检查新文件夹是否存在
        success = True
        for folder_type, mapping in self.rename_mapping.items():
            new_name = mapping['new']
            new_path = Path(new_name)
            
            if new_path.exists():
                print(f"   ✅ {new_name} 文件夹存在")
            else:
                print(f"   ❌ {new_name} 文件夹不存在")
                success = False
        
        # 检查关键文件
        backend_new = self.rename_mapping['sports-api']['new']
        key_files = [
            f"{backend_new}/complete_server.py",
            f"{backend_new}/config.py",
            f"{backend_new}/database.py"
        ]
        
        for file_path in key_files:
            if Path(file_path).exists():
                print(f"   ✅ 关键文件存在: {file_path}")
            else:
                print(f"   ⚠️  关键文件缺失: {file_path}")
        
        return success
    
    def generate_report(self):
        """生成重命名报告"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = f"folder_rename_report_{timestamp}.json"
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'rename_mapping': self.rename_mapping,
            'backup_location': str(self.backup_dir) if self.backup_dir else None,
            'processed_files': self.processed_files,
            'failed_files': self.failed_files,
            'summary': {
                'total_files_processed': len(self.processed_files),
                'total_files_failed': len(self.failed_files),
                'total_replacements': sum(item['replacements'] for item in self.processed_files)
            }
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📋 重命名报告已保存: {report_file}")
        return report_file
    
    def rollback(self):
        """回滚操作"""
        if not self.backup_dir or not self.backup_dir.exists():
            print("❌ 没有找到备份，无法回滚")
            return False
        
        print(f"🔄 从备份回滚: {self.backup_dir}")
        
        try:
            # 删除当前的重命名文件夹
            for folder_type, mapping in self.rename_mapping.items():
                new_name = mapping['new']
                new_path = Path(new_name)
                if new_path.exists():
                    shutil.rmtree(new_path)
            
            # 从备份恢复
            for item in self.backup_dir.iterdir():
                target = self.project_root / item.name
                if target.exists():
                    if target.is_dir():
                        shutil.rmtree(target)
                    else:
                        target.unlink()
                
                if item.is_dir():
                    shutil.copytree(item, target)
                else:
                    shutil.copy2(item, target)
            
            print("✅ 回滚完成")
            return True
            
        except Exception as e:
            print(f"❌ 回滚失败: {str(e)}")
            return False

def main():
    """主函数"""
    print("🏗️ 自动化文件夹重命名工具")
    print("=" * 60)
    print("⚠️  警告: 此操作将修改大量文件，请确保已备份重要数据")
    print()
    
    # 显示重命名选项
    print("📋 推荐的重命名方案:")
    print("1. 技术栈导向: backend → api-server, frontend → web-client")
    print("2. 功能导向: backend → sports-api, frontend → sports-web")
    print("3. 简洁架构: backend → server, frontend → client")
    print("4. 自定义方案")
    print()
    
    choice = input("请选择方案 (1-4): ").strip()
    
    renamer = AutomatedFolderRenamer()
    
    if choice == '1':
        renamer.set_rename_mapping('sports-api', 'api-server', 'sports-web', 'web-client')
    elif choice == '2':
        renamer.set_rename_mapping('sports-api', 'sports-api', 'sports-web', 'sports-web')
    elif choice == '3':
        renamer.set_rename_mapping('sports-api', 'server', 'sports-web', 'client')
    elif choice == '4':
        old_backend = input("当前backend文件夹名: ").strip() or 'sports-api'
        new_backend = input("新backend文件夹名: ").strip()
        old_frontend = input("当前frontend文件夹名: ").strip() or 'sports-web'
        new_frontend = input("新frontend文件夹名: ").strip()
        
        if not new_backend or not new_frontend:
            print("❌ 新文件夹名不能为空")
            return
        
        renamer.set_rename_mapping(old_backend, new_backend, old_frontend, new_frontend)
    else:
        print("❌ 无效选择")
        return
    
    print()
    confirm = input("确认执行重命名操作? (y/N): ").strip().lower()
    if confirm != 'y':
        print("❌ 操作已取消")
        return
    
    # 执行重命名流程
    print("\n🚀 开始执行重命名...")
    
    # 1. 创建备份
    if not renamer.create_backup():
        print("❌ 备份失败，操作终止")
        return
    
    # 2. 批量替换文件内容
    if not renamer.process_all_files():
        print("❌ 文件内容替换失败")
        rollback = input("是否回滚? (y/N): ").strip().lower()
        if rollback == 'y':
            renamer.rollback()
        return
    
    # 3. 重命名文件夹
    if not renamer.rename_folders():
        print("❌ 文件夹重命名失败")
        rollback = input("是否回滚? (y/N): ").strip().lower()
        if rollback == 'y':
            renamer.rollback()
        return
    
    # 4. 更新配置文件
    renamer.update_config_files()
    
    # 5. 验证结果
    if renamer.verify_rename_success():
        print("\n🎉 重命名操作成功完成!")
    else:
        print("\n⚠️  重命名可能存在问题，请检查")
    
    # 6. 生成报告
    report_file = renamer.generate_report()
    
    print(f"\n📋 操作总结:")
    print(f"   📦 备份位置: {renamer.backup_dir}")
    print(f"   📄 处理文件: {len(renamer.processed_files)} 个")
    print(f"   🔄 总替换: {sum(item['replacements'] for item in renamer.processed_files)} 处")
    print(f"   📋 详细报告: {report_file}")
    
    print(f"\n💡 下一步:")
    print(f"   1. 测试系统功能是否正常")
    print(f"   2. 如有问题，可使用备份回滚")
    print(f"   3. 确认无误后可删除备份文件夹")

if __name__ == "__main__":
    main()