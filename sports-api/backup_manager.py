#!/usr/bin/env python3
"""
备份管理器 - 数据备份和恢复功能
实现需求 6.1, 6.2, 6.3, 6.4, 6.5
"""

import os
import shutil
import sqlite3
import logging
import time
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path
import hashlib
import json

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackupManager:
    """备份管理器 - 负责数据库备份和恢复"""
    
    def __init__(self, db_path: str = "sports_teaching.db", backup_dir: str = "database/backups"):
        self.db_path = Path(db_path)
        self.backup_dir = Path(backup_dir)
        self.max_backups = 10  # 保留最近10个备份
        self.logger = logger
        
        # 确保备份目录存在
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"📁 备份管理器初始化: 数据库={self.db_path}, 备份目录={self.backup_dir}")
    
    def create_backup(self, operation_name: str = "manual") -> Optional[str]:
        """
        创建数据库备份
        需求 6.1: 在重要操作前自动创建备份
        需求 6.2: 使用时间戳命名备份文件
        """
        try:
            if not self.db_path.exists():
                self.logger.warning(f"⚠️ 数据库文件不存在: {self.db_path}")
                return None
            
            # 生成时间戳文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}_{operation_name}.db"
            backup_path = self.backup_dir / backup_filename
            
            # 复制数据库文件
            shutil.copy2(self.db_path, backup_path)
            
            # 设置备份文件的修改时间为当前时间，确保时间戳正确
            import os
            current_time = time.time()
            os.utime(backup_path, (current_time, current_time))
            
            # 生成备份元数据
            metadata = self._generate_backup_metadata(backup_path, operation_name)
            metadata_path = backup_path.with_suffix('.json')
            
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ 备份创建成功: {backup_filename}")
            
            # 清理旧备份
            self._cleanup_old_backups()
            
            return str(backup_path)
            
        except Exception as e:
            self.logger.error(f"❌ 备份创建失败: {str(e)}")
            return None
    
    def restore_backup(self, backup_path: str) -> bool:
        """
        从备份恢复数据
        需求 6.3: 提供数据恢复功能
        需求 6.4: 验证备份文件完整性
        """
        try:
            backup_file = Path(backup_path)
            
            if not backup_file.exists():
                self.logger.error(f"❌ 备份文件不存在: {backup_path}")
                return False
            
            # 验证备份文件完整性
            if not self._validate_backup_integrity(backup_file):
                self.logger.error(f"❌ 备份文件完整性验证失败: {backup_path}")
                return False
            
            # 创建当前数据库的备份（恢复前备份）
            pre_restore_backup = self.create_backup("pre_restore")
            if pre_restore_backup:
                self.logger.info(f"📦 恢复前备份已创建: {pre_restore_backup}")
            
            # 恢复数据库
            shutil.copy2(backup_file, self.db_path)
            
            self.logger.info(f"✅ 数据恢复成功: 从 {backup_path} 恢复到 {self.db_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 数据恢复失败: {str(e)}")
            return False
    
    def list_backups(self) -> List[Dict]:
        """列出所有可用的备份"""
        backups = []
        
        try:
            backup_files = list(self.backup_dir.glob("backup_*.db"))
            
            for backup_file in backup_files:
                metadata_file = backup_file.with_suffix('.json')
                
                backup_info = {
                    'filename': backup_file.name,
                    'path': str(backup_file),
                    'size': backup_file.stat().st_size,
                    'created_at': datetime.fromtimestamp(backup_file.stat().st_mtime),
                    'metadata': None
                }
                
                # 读取元数据
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r', encoding='utf-8') as f:
                            backup_info['metadata'] = json.load(f)
                    except Exception as e:
                        self.logger.warning(f"⚠️ 读取备份元数据失败: {metadata_file}, {str(e)}")
                
                backups.append(backup_info)
            
            # 按文件修改时间排序（最新的在前）- 使用文件系统时间戳确保准确性
            backups.sort(key=lambda x: x['created_at'], reverse=True)
            
        except Exception as e:
            self.logger.error(f"❌ 列出备份失败: {str(e)}")
        
        return backups
    
    def get_backup_info(self, backup_path: str) -> Optional[Dict]:
        """获取备份文件详细信息"""
        try:
            backup_file = Path(backup_path)
            
            if not backup_file.exists():
                return None
            
            metadata_file = backup_file.with_suffix('.json')
            metadata = None
            
            if metadata_file.exists():
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
            
            # 获取数据库统计信息
            db_stats = self._get_database_stats(backup_file)
            
            return {
                'filename': backup_file.name,
                'path': str(backup_file),
                'size': backup_file.stat().st_size,
                'created_at': datetime.fromtimestamp(backup_file.stat().st_mtime),
                'metadata': metadata,
                'database_stats': db_stats,
                'is_valid': self._validate_backup_integrity(backup_file)
            }
            
        except Exception as e:
            self.logger.error(f"❌ 获取备份信息失败: {str(e)}")
            return None
    
    def delete_backup(self, backup_path: str) -> bool:
        """删除指定的备份文件"""
        try:
            backup_file = Path(backup_path)
            metadata_file = backup_file.with_suffix('.json')
            
            # 删除备份文件
            if backup_file.exists():
                backup_file.unlink()
            
            # 删除元数据文件
            if metadata_file.exists():
                metadata_file.unlink()
            
            self.logger.info(f"🗑️ 备份删除成功: {backup_file.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 删除备份失败: {str(e)}")
            return False
    
    def _generate_backup_metadata(self, backup_path: Path, operation_name: str) -> Dict:
        """生成备份元数据"""
        try:
            # 计算文件哈希
            file_hash = self._calculate_file_hash(backup_path)
            
            # 获取数据库统计信息
            db_stats = self._get_database_stats(backup_path)
            
            return {
                'backup_filename': backup_path.name,
                'operation_name': operation_name,
                'created_at': datetime.now().isoformat(),
                'original_db_path': str(self.db_path),
                'file_size': backup_path.stat().st_size,
                'file_hash': file_hash,
                'database_stats': db_stats,
                'backup_manager_version': '1.0'
            }
            
        except Exception as e:
            self.logger.error(f"❌ 生成备份元数据失败: {str(e)}")
            return {}
    
    def _validate_backup_integrity(self, backup_path: Path) -> bool:
        """验证备份文件完整性"""
        try:
            # 1. 检查文件是否存在且不为空
            if not backup_path.exists() or backup_path.stat().st_size == 0:
                return False
            
            # 2. 尝试打开SQLite数据库
            conn = sqlite3.connect(str(backup_path))
            try:
                cursor = conn.cursor()
                
                # 3. 执行基本查询验证数据库结构
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                # 4. 检查必要的表是否存在
                required_tables = {'students', 'classes', 'student_class_relations'}
                existing_tables = {table[0] for table in tables}
                
                if not required_tables.issubset(existing_tables):
                    return False
                
                # 5. 验证数据完整性（检查是否能正常查询）
                cursor.execute("SELECT COUNT(*) FROM students")
                cursor.fetchone()
                
                cursor.execute("SELECT COUNT(*) FROM classes")
                cursor.fetchone()
                
                cursor.execute("SELECT COUNT(*) FROM student_class_relations")
                cursor.fetchone()
                
            finally:
                conn.close()
            
            # 6. 验证文件哈希（如果有元数据）
            metadata_file = backup_path.with_suffix('.json')
            if metadata_file.exists():
                try:
                    with open(metadata_file, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                    
                    stored_hash = metadata.get('file_hash')
                    if stored_hash:
                        current_hash = self._calculate_file_hash(backup_path)
                        if stored_hash != current_hash:
                            self.logger.warning(f"⚠️ 备份文件哈希不匹配: {backup_path.name}")
                            return False
                except Exception:
                    # 元数据读取失败不影响备份有效性
                    pass
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 备份完整性验证失败: {str(e)}")
            return False
    
    def _get_database_stats(self, db_path: Path) -> Dict:
        """获取数据库统计信息"""
        try:
            conn = sqlite3.connect(str(db_path))
            try:
                cursor = conn.cursor()
                
                stats = {}
                
                # 获取各表的记录数
                tables = ['students', 'classes', 'student_class_relations']
                for table in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        stats[f'{table}_count'] = count
                    except Exception:
                        stats[f'{table}_count'] = 0
                
                return stats
            finally:
                conn.close()
            
        except Exception as e:
            self.logger.error(f"❌ 获取数据库统计信息失败: {str(e)}")
            return {}
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """计算文件MD5哈希"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"❌ 计算文件哈希失败: {str(e)}")
            return ""
    
    def _cleanup_old_backups(self):
        """
        清理旧备份文件
        需求 6.5: 保留最近10个备份文件，自动清理旧备份
        """
        try:
            # 获取所有备份文件，按修改时间排序
            backup_files = list(self.backup_dir.glob("backup_*.db"))
            
            if len(backup_files) <= self.max_backups:
                return
            
            # 按修改时间排序（最新的在前）- 确保保留最新的备份
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # 保留最新的max_backups个备份，删除其余的
            files_to_keep = backup_files[:self.max_backups]
            files_to_delete = backup_files[self.max_backups:]
            
            self.logger.info(f"🧹 备份清理: 保留最新的 {len(files_to_keep)} 个备份，删除 {len(files_to_delete)} 个旧备份")
            
            # 删除超出限制的旧备份
            for backup_file in files_to_delete:
                metadata_file = backup_file.with_suffix('.json')
                
                # 删除备份文件
                if backup_file.exists():
                    backup_file.unlink()
                    self.logger.info(f"🧹 清理旧备份: {backup_file.name}")
                
                # 删除元数据文件
                if metadata_file.exists():
                    metadata_file.unlink()
            
            self.logger.info(f"🧹 备份清理完成: 删除了 {len(files_to_delete)} 个旧备份")
            
        except Exception as e:
            self.logger.error(f"❌ 清理旧备份失败: {str(e)}")
    
    def backup_before_operation(self, operation_name: str) -> Optional[str]:
        """
        在重要操作前创建备份的便捷方法
        需求 6.1: 在重要操作前自动创建备份
        """
        self.logger.info(f"📦 准备执行操作: {operation_name}, 创建备份中...")
        backup_path = self.create_backup(operation_name)
        
        if backup_path:
            self.logger.info(f"✅ 操作前备份完成: {backup_path}")
        else:
            self.logger.warning(f"⚠️ 操作前备份失败，但操作将继续")
        
        return backup_path

# 便捷函数
def create_backup_manager(db_path: str = "sports_teaching.db") -> BackupManager:
    """创建备份管理器实例"""
    return BackupManager(db_path)

def backup_database(operation_name: str = "manual") -> Optional[str]:
    """快速备份数据库"""
    manager = create_backup_manager()
    return manager.create_backup(operation_name)

def restore_database(backup_path: str) -> bool:
    """快速恢复数据库"""
    manager = create_backup_manager()
    return manager.restore_backup(backup_path)

def list_available_backups() -> List[Dict]:
    """列出可用备份"""
    manager = create_backup_manager()
    return manager.list_backups()

if __name__ == "__main__":
    # 测试备份管理器
    print("🧪 测试备份管理器...")
    
    manager = create_backup_manager()
    
    # 创建测试备份
    backup_path = manager.create_backup("test")
    if backup_path:
        print(f"✅ 测试备份创建成功: {backup_path}")
        
        # 验证备份
        backup_info = manager.get_backup_info(backup_path)
        if backup_info:
            print(f"📊 备份信息: {backup_info['filename']}")
            print(f"   大小: {backup_info['size']} 字节")
            print(f"   有效性: {'✅ 有效' if backup_info['is_valid'] else '❌ 无效'}")
            if backup_info['database_stats']:
                stats = backup_info['database_stats']
                print(f"   学生数: {stats.get('students_count', 0)}")
                print(f"   班级数: {stats.get('classes_count', 0)}")
                print(f"   关联数: {stats.get('student_class_relations_count', 0)}")
    
    # 列出所有备份
    backups = manager.list_backups()
    print(f"\n📋 共有 {len(backups)} 个备份文件")
    for backup in backups[:3]:  # 显示前3个
        print(f"   - {backup['filename']} ({backup['created_at']})")