#!/usr/bin/env python3
"""
安全删除管理器 - 清空数据和永久删除功能
实现需求 5.1, 5.2, 5.3, 5.4, 5.5
"""

import sqlite3
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
from backup_manager import BackupManager

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SafeDeleteManager:
    """安全删除管理器 - 负责数据清空和永久删除操作"""
    
    def __init__(self, db_path: str = "sports_teaching.db"):
        self.db_path = Path(db_path)
        self.backup_manager = BackupManager(db_path)
        self.logger = logger
        
        self.logger.info(f"🗑️ 安全删除管理器初始化: 数据库={self.db_path}")
    
    def clear_all_data(self, admin_user_id: Optional[int] = None) -> Dict:
        """
        清空所有数据（软删除）
        需求 5.1: 将数据标记为非活跃状态（软删除）
        需求 5.3: 操作前自动创建备份
        需求 5.5: 记录详细的操作日志
        """
        try:
            self.logger.info("🧹 开始清空数据操作（软删除）...")
            
            # 创建操作前备份
            backup_path = self.backup_manager.backup_before_operation("clear_all_data")
            if not backup_path:
                self.logger.warning("⚠️ 备份创建失败，但清空操作将继续")
            
            # 连接数据库
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            try:
                # 开始事务
                conn.execute("BEGIN TRANSACTION")
                
                # 统计操作前的数据
                cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'active'")
                active_students_before = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM classes WHERE status = 'active'")
                active_classes_before = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
                active_relations_before = cursor.fetchone()[0]
                
                # 软删除学生数据（标记为非活跃）
                cursor.execute("""
                    UPDATE students 
                    SET status = 'inactive', 
                        updated_at = CURRENT_TIMESTAMP 
                    WHERE status = 'active'
                """)
                students_affected = cursor.rowcount
                
                # 软删除班级数据（标记为非活跃）
                cursor.execute("""
                    UPDATE classes 
                    SET status = 'inactive', 
                        updated_at = CURRENT_TIMESTAMP 
                    WHERE status = 'active'
                """)
                classes_affected = cursor.rowcount
                
                # 软删除学生-班级关联（标记为非当前）
                cursor.execute("""
                    UPDATE student_class_relations 
                    SET is_current = 0, 
                        updated_at = CURRENT_TIMESTAMP 
                    WHERE is_current = 1
                """)
                relations_affected = cursor.rowcount
                
                # 记录操作日志
                operation_log = {
                    'operation': 'clear_all_data',
                    'operation_type': 'soft_delete',
                    'timestamp': datetime.now().isoformat(),
                    'admin_user_id': admin_user_id,
                    'backup_path': backup_path,
                    'data_before': {
                        'active_students': active_students_before,
                        'active_classes': active_classes_before,
                        'active_relations': active_relations_before
                    },
                    'affected_records': {
                        'students': students_affected,
                        'classes': classes_affected,
                        'relations': relations_affected
                    }
                }
                
                # 插入操作日志到数据库
                cursor.execute("""
                    INSERT INTO operation_logs (
                        operation_type, operation_data, admin_user_id, created_at
                    ) VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    'clear_all_data',
                    str(operation_log),
                    admin_user_id
                ))
                
                # 提交事务
                conn.commit()
                
                self.logger.info(f"✅ 数据清空完成: 学生 {students_affected} 条, 班级 {classes_affected} 条, 关联 {relations_affected} 条")
                
                return {
                    'success': True,
                    'operation': 'clear_all_data',
                    'backup_path': backup_path,
                    'affected_records': operation_log['affected_records'],
                    'message': f'成功清空数据：学生 {students_affected} 条，班级 {classes_affected} 条，关联 {relations_affected} 条'
                }
                
            except Exception as e:
                # 回滚事务
                conn.rollback()
                raise e
            finally:
                conn.close()
                
        except Exception as e:
            error_msg = f"清空数据操作失败: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return {
                'success': False,
                'operation': 'clear_all_data',
                'error': error_msg,
                'message': '数据清空操作失败，请检查日志'
            }
    
    def permanent_delete_all(self, admin_user_id: Optional[int] = None, confirmation_code: str = None) -> Dict:
        """
        永久删除所有数据（硬删除）
        需求 5.2: 物理删除所有学生和班级数据
        需求 5.4: 要求管理员确认操作
        需求 5.5: 记录详细的删除日志
        """
        try:
            # 验证确认码
            expected_confirmation = "PERMANENT_DELETE_ALL_DATA"
            if confirmation_code != expected_confirmation:
                self.logger.warning("⚠️ 永久删除操作被拒绝：确认码不正确")
                return {
                    'success': False,
                    'operation': 'permanent_delete_all',
                    'error': '确认码不正确',
                    'message': f'永久删除需要确认码: {expected_confirmation}'
                }
            
            self.logger.info("🔥 开始永久删除操作（硬删除）...")
            
            # 创建操作前备份
            backup_path = self.backup_manager.backup_before_operation("permanent_delete_all")
            if not backup_path:
                self.logger.error("❌ 备份创建失败，永久删除操作中止")
                return {
                    'success': False,
                    'operation': 'permanent_delete_all',
                    'error': '备份创建失败',
                    'message': '为了安全，永久删除操作需要先创建备份'
                }
            
            # 连接数据库
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            try:
                # 开始事务
                conn.execute("BEGIN TRANSACTION")
                
                # 统计操作前的数据
                cursor.execute("SELECT COUNT(*) FROM students")
                total_students_before = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM classes")
                total_classes_before = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM student_class_relations")
                total_relations_before = cursor.fetchone()[0]
                
                # 永久删除学生-班级关联
                cursor.execute("DELETE FROM student_class_relations")
                relations_deleted = cursor.rowcount
                
                # 永久删除学生数据
                cursor.execute("DELETE FROM students")
                students_deleted = cursor.rowcount
                
                # 永久删除班级数据
                cursor.execute("DELETE FROM classes")
                classes_deleted = cursor.rowcount
                
                # 重置自增ID（可选）
                cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')")
                
                # 记录操作日志
                operation_log = {
                    'operation': 'permanent_delete_all',
                    'operation_type': 'hard_delete',
                    'timestamp': datetime.now().isoformat(),
                    'admin_user_id': admin_user_id,
                    'confirmation_code': confirmation_code,
                    'backup_path': backup_path,
                    'data_before': {
                        'total_students': total_students_before,
                        'total_classes': total_classes_before,
                        'total_relations': total_relations_before
                    },
                    'deleted_records': {
                        'students': students_deleted,
                        'classes': classes_deleted,
                        'relations': relations_deleted
                    }
                }
                
                # 插入操作日志到数据库
                cursor.execute("""
                    INSERT INTO operation_logs (
                        operation_type, operation_data, admin_user_id, created_at
                    ) VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    'permanent_delete_all',
                    str(operation_log),
                    admin_user_id
                ))
                
                # 提交事务
                conn.commit()
                
                self.logger.info(f"🔥 永久删除完成: 学生 {students_deleted} 条, 班级 {classes_deleted} 条, 关联 {relations_deleted} 条")
                
                return {
                    'success': True,
                    'operation': 'permanent_delete_all',
                    'backup_path': backup_path,
                    'deleted_records': operation_log['deleted_records'],
                    'message': f'成功永久删除数据：学生 {students_deleted} 条，班级 {classes_deleted} 条，关联 {relations_deleted} 条'
                }
                
            except Exception as e:
                # 回滚事务
                conn.rollback()
                raise e
            finally:
                conn.close()
                
        except Exception as e:
            error_msg = f"永久删除操作失败: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return {
                'success': False,
                'operation': 'permanent_delete_all',
                'error': error_msg,
                'message': '永久删除操作失败，请检查日志'
            }
    
    def get_data_statistics(self) -> Dict:
        """获取数据统计信息"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 活跃数据统计
            cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'active'")
            active_students = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'inactive'")
            inactive_students = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM classes WHERE status = 'active'")
            active_classes = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM classes WHERE status = 'inactive'")
            inactive_classes = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
            active_relations = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 0")
            inactive_relations = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'students': {
                    'active': active_students,
                    'inactive': inactive_students,
                    'total': active_students + inactive_students
                },
                'classes': {
                    'active': active_classes,
                    'inactive': inactive_classes,
                    'total': active_classes + inactive_classes
                },
                'relations': {
                    'active': active_relations,
                    'inactive': inactive_relations,
                    'total': active_relations + inactive_relations
                }
            }
            
        except Exception as e:
            self.logger.error(f"❌ 获取数据统计失败: {str(e)}")
            return {}
    
    def restore_from_backup(self, backup_path: str, admin_user_id: Optional[int] = None) -> Dict:
        """从备份恢复数据"""
        try:
            self.logger.info(f"🔄 开始从备份恢复数据: {backup_path}")
            
            # 使用备份管理器恢复数据
            success = self.backup_manager.restore_backup(backup_path)
            
            if success:
                # 记录恢复操作日志
                operation_log = {
                    'operation': 'restore_from_backup',
                    'timestamp': datetime.now().isoformat(),
                    'admin_user_id': admin_user_id,
                    'backup_path': backup_path
                }
                
                # 连接数据库记录日志
                conn = sqlite3.connect(str(self.db_path))
                cursor = conn.cursor()
                
                try:
                    cursor.execute("""
                        INSERT INTO operation_logs (
                            operation_type, operation_data, admin_user_id, created_at
                        ) VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                    """, (
                        'restore_from_backup',
                        str(operation_log),
                        admin_user_id
                    ))
                    conn.commit()
                except Exception as e:
                    self.logger.warning(f"⚠️ 记录恢复日志失败: {str(e)}")
                finally:
                    conn.close()
                
                self.logger.info("✅ 数据恢复成功")
                return {
                    'success': True,
                    'operation': 'restore_from_backup',
                    'backup_path': backup_path,
                    'message': '数据恢复成功'
                }
            else:
                return {
                    'success': False,
                    'operation': 'restore_from_backup',
                    'error': '备份恢复失败',
                    'message': '数据恢复失败，请检查备份文件'
                }
                
        except Exception as e:
            error_msg = f"数据恢复操作失败: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return {
                'success': False,
                'operation': 'restore_from_backup',
                'error': error_msg,
                'message': '数据恢复操作失败，请检查日志'
            }
    
    def create_operation_logs_table(self):
        """创建操作日志表（如果不存在）"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS operation_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operation_type TEXT NOT NULL,
                    operation_data TEXT,
                    admin_user_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"❌ 创建操作日志表失败: {str(e)}")

# 便捷函数
def create_safe_delete_manager(db_path: str = "sports_teaching.db") -> SafeDeleteManager:
    """创建安全删除管理器实例"""
    return SafeDeleteManager(db_path)

def clear_all_data(admin_user_id: Optional[int] = None) -> Dict:
    """快速清空所有数据"""
    manager = create_safe_delete_manager()
    return manager.clear_all_data(admin_user_id)

def permanent_delete_all(admin_user_id: Optional[int] = None, confirmation_code: str = None) -> Dict:
    """快速永久删除所有数据"""
    manager = create_safe_delete_manager()
    return manager.permanent_delete_all(admin_user_id, confirmation_code)

def get_data_statistics() -> Dict:
    """快速获取数据统计"""
    manager = create_safe_delete_manager()
    return manager.get_data_statistics()

if __name__ == "__main__":
    # 测试安全删除管理器
    print("🧪 测试安全删除管理器...")
    
    manager = create_safe_delete_manager()
    
    # 确保操作日志表存在
    manager.create_operation_logs_table()
    
    # 获取数据统计
    stats = manager.get_data_statistics()
    print(f"📊 当前数据统计:")
    print(f"   学生: 活跃 {stats.get('students', {}).get('active', 0)}, 非活跃 {stats.get('students', {}).get('inactive', 0)}")
    print(f"   班级: 活跃 {stats.get('classes', {}).get('active', 0)}, 非活跃 {stats.get('classes', {}).get('inactive', 0)}")
    print(f"   关联: 活跃 {stats.get('relations', {}).get('active', 0)}, 非活跃 {stats.get('relations', {}).get('inactive', 0)}")