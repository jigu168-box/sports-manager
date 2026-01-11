#!/usr/bin/env python3
"""
安全删除管理器测试
验证任务 7: 删除操作安全实现
"""

import sys
sys.path.append('backend')

from safe_delete_manager import SafeDeleteManager, create_safe_delete_manager
import tempfile
import shutil
import sqlite3
from pathlib import Path
import json
import time

class TestSafeDeleteManager:
    """安全删除管理器测试类"""
    
    def setup_method(self):
        """测试前准备"""
        # 创建临时目录
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_db_path = self.temp_dir / "test_sports_teaching.db"
        self.backup_dir = self.temp_dir / "backups"
        
        # 创建测试数据库
        self._create_test_database()
        
        # 创建安全删除管理器
        self.safe_delete_manager = SafeDeleteManager(db_path=str(self.test_db_path))
        
        # 确保操作日志表存在
        self.safe_delete_manager.create_operation_logs_table()
    
    def teardown_method(self):
        """测试后清理"""
        if hasattr(self, 'temp_dir') and self.temp_dir.exists():
            try:
                # 强制关闭可能的数据库连接
                import gc
                gc.collect()
                time.sleep(0.1)
                shutil.rmtree(self.temp_dir)
            except Exception as e:
                print(f"清理临时目录失败: {e}")
                # 在Windows上，如果文件被占用，尝试重命名后删除
                try:
                    import uuid
                    temp_name = self.temp_dir.parent / f"temp_to_delete_{uuid.uuid4().hex[:8]}"
                    self.temp_dir.rename(temp_name)
                    shutil.rmtree(temp_name)
                except Exception:
                    print(f"无法删除临时目录: {self.temp_dir}")
                    pass
    
    def _create_test_database(self):
        """创建测试数据库"""
        conn = sqlite3.connect(str(self.test_db_path))
        cursor = conn.cursor()
        
        # 创建测试表
        cursor.execute('''
            CREATE TABLE students (
                id INTEGER PRIMARY KEY,
                real_name TEXT NOT NULL,
                student_no TEXT UNIQUE,
                gender TEXT,
                status TEXT DEFAULT 'active',
                enrollment_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE classes (
                id INTEGER PRIMARY KEY,
                class_name TEXT NOT NULL,
                class_code TEXT UNIQUE,
                grade_code TEXT,
                grade TEXT,
                academic_year TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE student_class_relations (
                id INTEGER PRIMARY KEY,
                student_id INTEGER,
                class_id INTEGER,
                is_current INTEGER DEFAULT 1,
                academic_year TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (class_id) REFERENCES classes (id)
            )
        ''')
        
        # 插入测试数据
        cursor.execute("INSERT INTO students (real_name, student_no, gender, status, enrollment_date) VALUES (?, ?, ?, ?, ?)",
                      ("测试学生1", "TEST001", "male", "active", "2023-09-01"))
        cursor.execute("INSERT INTO students (real_name, student_no, gender, status, enrollment_date) VALUES (?, ?, ?, ?, ?)",
                      ("测试学生2", "TEST002", "female", "active", "2023-09-01"))
        cursor.execute("INSERT INTO students (real_name, student_no, gender, status, enrollment_date) VALUES (?, ?, ?, ?, ?)",
                      ("非活跃学生", "TEST003", "male", "inactive", "2023-09-01"))
        
        cursor.execute("INSERT INTO classes (class_name, class_code, grade_code, grade, academic_year, status) VALUES (?, ?, ?, ?, ?, ?)",
                      ("测试班级1", "TEST01", "01", "一年级", "2023-2024", "active"))
        cursor.execute("INSERT INTO classes (class_name, class_code, grade_code, grade, academic_year, status) VALUES (?, ?, ?, ?, ?, ?)",
                      ("非活跃班级", "TEST02", "02", "二年级", "2023-2024", "inactive"))
        
        cursor.execute("INSERT INTO student_class_relations (student_id, class_id, is_current, academic_year) VALUES (?, ?, ?, ?)",
                      (1, 1, 1, "2023-2024"))
        cursor.execute("INSERT INTO student_class_relations (student_id, class_id, is_current, academic_year) VALUES (?, ?, ?, ?)",
                      (2, 1, 1, "2023-2024"))
        cursor.execute("INSERT INTO student_class_relations (student_id, class_id, is_current, academic_year) VALUES (?, ?, ?, ?)",
                      (3, 2, 0, "2023-2024"))  # 非当前关联
        
        conn.commit()
        conn.close()
    
    def test_get_data_statistics(self):
        """测试获取数据统计功能"""
        print("测试获取数据统计功能...")
        
        stats = self.safe_delete_manager.get_data_statistics()
        
        assert stats is not None, "应该能获取数据统计"
        assert 'students' in stats, "应该包含学生统计"
        assert 'classes' in stats, "应该包含班级统计"
        assert 'relations' in stats, "应该包含关联统计"
        
        # 验证学生统计
        assert stats['students']['active'] == 2, "应该有2个活跃学生"
        assert stats['students']['inactive'] == 1, "应该有1个非活跃学生"
        assert stats['students']['total'] == 3, "应该总共有3个学生"
        
        # 验证班级统计
        assert stats['classes']['active'] == 1, "应该有1个活跃班级"
        assert stats['classes']['inactive'] == 1, "应该有1个非活跃班级"
        assert stats['classes']['total'] == 2, "应该总共有2个班级"
        
        # 验证关联统计
        assert stats['relations']['active'] == 2, "应该有2个活跃关联"
        assert stats['relations']['inactive'] == 1, "应该有1个非活跃关联"
        assert stats['relations']['total'] == 3, "应该总共有3个关联"
        
        print("✅ 获取数据统计功能测试通过")
    
    def test_clear_all_data(self):
        """测试清空数据功能（软删除）"""
        print("测试清空数据功能（软删除）...")
        
        # 获取操作前的统计
        stats_before = self.safe_delete_manager.get_data_statistics()
        
        # 执行清空操作
        result = self.safe_delete_manager.clear_all_data(admin_user_id=1)
        
        assert result['success'], f"清空操作应该成功: {result.get('error', '')}"
        assert result['operation'] == 'clear_all_data', "操作类型应该正确"
        assert 'backup_path' in result, "应该包含备份路径"
        assert 'affected_records' in result, "应该包含受影响的记录数"
        
        # 验证受影响的记录数
        affected = result['affected_records']
        assert affected['students'] == 2, "应该影响2个活跃学生"
        assert affected['classes'] == 1, "应该影响1个活跃班级"
        assert affected['relations'] == 2, "应该影响2个活跃关联"
        
        # 获取操作后的统计
        stats_after = self.safe_delete_manager.get_data_statistics()
        
        # 验证软删除效果
        assert stats_after['students']['active'] == 0, "活跃学生应该为0"
        assert stats_after['students']['inactive'] == 3, "非活跃学生应该为3"
        assert stats_after['classes']['active'] == 0, "活跃班级应该为0"
        assert stats_after['classes']['inactive'] == 2, "非活跃班级应该为2"
        assert stats_after['relations']['active'] == 0, "活跃关联应该为0"
        assert stats_after['relations']['inactive'] == 3, "非活跃关联应该为3"
        
        # 验证备份文件存在
        backup_path = Path(result['backup_path'])
        assert backup_path.exists(), "备份文件应该存在"
        
        print("✅ 清空数据功能测试通过")
    
    def test_permanent_delete_all_without_confirmation(self):
        """测试永久删除功能（无确认码）"""
        print("测试永久删除功能（无确认码）...")
        
        # 尝试不提供确认码的永久删除
        result = self.safe_delete_manager.permanent_delete_all(admin_user_id=1)
        
        assert not result['success'], "没有确认码的永久删除应该失败"
        assert result['operation'] == 'permanent_delete_all', "操作类型应该正确"
        assert '确认码不正确' in result['error'], "应该提示确认码错误"
        
        # 尝试错误的确认码
        result = self.safe_delete_manager.permanent_delete_all(
            admin_user_id=1, 
            confirmation_code="WRONG_CODE"
        )
        
        assert not result['success'], "错误确认码的永久删除应该失败"
        assert '确认码不正确' in result['error'], "应该提示确认码错误"
        
        print("✅ 永久删除功能（无确认码）测试通过")
    
    def test_permanent_delete_all_with_confirmation(self):
        """测试永久删除功能（有确认码）"""
        print("测试永久删除功能（有确认码）...")
        
        # 获取操作前的统计
        stats_before = self.safe_delete_manager.get_data_statistics()
        
        # 执行永久删除操作
        result = self.safe_delete_manager.permanent_delete_all(
            admin_user_id=1,
            confirmation_code="PERMANENT_DELETE_ALL_DATA"
        )
        
        assert result['success'], f"永久删除操作应该成功: {result.get('error', '')}"
        assert result['operation'] == 'permanent_delete_all', "操作类型应该正确"
        assert 'backup_path' in result, "应该包含备份路径"
        assert 'deleted_records' in result, "应该包含删除的记录数"
        
        # 验证删除的记录数
        deleted = result['deleted_records']
        assert deleted['students'] == 3, "应该删除3个学生"
        assert deleted['classes'] == 2, "应该删除2个班级"
        assert deleted['relations'] == 3, "应该删除3个关联"
        
        # 获取操作后的统计
        stats_after = self.safe_delete_manager.get_data_statistics()
        
        # 验证永久删除效果
        assert stats_after['students']['total'] == 0, "学生总数应该为0"
        assert stats_after['classes']['total'] == 0, "班级总数应该为0"
        assert stats_after['relations']['total'] == 0, "关联总数应该为0"
        
        # 验证备份文件存在
        backup_path = Path(result['backup_path'])
        assert backup_path.exists(), "备份文件应该存在"
        
        print("✅ 永久删除功能（有确认码）测试通过")
    
    def test_restore_from_backup(self):
        """测试从备份恢复数据功能"""
        print("测试从备份恢复数据功能...")
        
        # 先创建一个备份
        backup_path = self.safe_delete_manager.backup_manager.create_backup("test_restore")
        assert backup_path is not None, "应该能创建备份"
        
        # 执行永久删除
        delete_result = self.safe_delete_manager.permanent_delete_all(
            admin_user_id=1,
            confirmation_code="PERMANENT_DELETE_ALL_DATA"
        )
        assert delete_result['success'], "永久删除应该成功"
        
        # 验证数据已删除
        stats_after_delete = self.safe_delete_manager.get_data_statistics()
        assert stats_after_delete['students']['total'] == 0, "删除后学生总数应该为0"
        
        # 从备份恢复数据
        restore_result = self.safe_delete_manager.restore_from_backup(
            backup_path=backup_path,
            admin_user_id=1
        )
        
        assert restore_result['success'], f"恢复操作应该成功: {restore_result.get('error', '')}"
        assert restore_result['operation'] == 'restore_from_backup', "操作类型应该正确"
        assert restore_result['backup_path'] == backup_path, "备份路径应该正确"
        
        # 验证数据已恢复
        stats_after_restore = self.safe_delete_manager.get_data_statistics()
        assert stats_after_restore['students']['total'] > 0, "恢复后应该有学生数据"
        assert stats_after_restore['classes']['total'] > 0, "恢复后应该有班级数据"
        assert stats_after_restore['relations']['total'] > 0, "恢复后应该有关联数据"
        
        print("✅ 从备份恢复数据功能测试通过")
    
    def test_operation_logs(self):
        """测试操作日志记录功能"""
        print("测试操作日志记录功能...")
        
        # 执行清空操作
        clear_result = self.safe_delete_manager.clear_all_data(admin_user_id=1)
        assert clear_result['success'], "清空操作应该成功"
        
        # 检查操作日志是否记录
        conn = sqlite3.connect(str(self.test_db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM operation_logs WHERE operation_type = 'clear_all_data'")
        clear_log_count = cursor.fetchone()[0]
        assert clear_log_count >= 1, "应该记录清空操作日志"
        
        # 获取最新的清空操作日志
        cursor.execute("""
            SELECT operation_data, admin_user_id 
            FROM operation_logs 
            WHERE operation_type = 'clear_all_data' 
            ORDER BY created_at DESC 
            LIMIT 1
        """)
        log_row = cursor.fetchone()
        assert log_row is not None, "应该有清空操作日志"
        
        operation_data, admin_user_id = log_row
        assert admin_user_id == 1, "管理员用户ID应该正确"
        assert 'clear_all_data' in operation_data, "操作数据应该包含操作类型"
        
        conn.close()
        
        print("✅ 操作日志记录功能测试通过")
    
    def test_backup_creation_before_operations(self):
        """测试操作前自动备份创建"""
        print("测试操作前自动备份创建...")
        
        # 获取操作前的备份数量
        backups_before = self.safe_delete_manager.backup_manager.list_backups()
        backup_count_before = len(backups_before)
        
        # 执行清空操作
        clear_result = self.safe_delete_manager.clear_all_data(admin_user_id=1)
        assert clear_result['success'], "清空操作应该成功"
        
        # 验证备份已创建
        backups_after_clear = self.safe_delete_manager.backup_manager.list_backups()
        assert len(backups_after_clear) == backup_count_before + 1, "清空操作应该创建一个备份"
        
        # 执行永久删除操作
        delete_result = self.safe_delete_manager.permanent_delete_all(
            admin_user_id=1,
            confirmation_code="PERMANENT_DELETE_ALL_DATA"
        )
        assert delete_result['success'], "永久删除操作应该成功"
        
        # 验证又创建了一个备份
        backups_after_delete = self.safe_delete_manager.backup_manager.list_backups()
        assert len(backups_after_delete) == backup_count_before + 2, "永久删除操作应该再创建一个备份"
        
        # 验证备份文件名包含操作名称
        latest_backups = [backup['filename'] for backup in backups_after_delete[:2]]
        has_clear_backup = any('clear_all_data' in name for name in latest_backups)
        has_delete_backup = any('permanent_delete_all' in name for name in latest_backups)
        
        assert has_clear_backup, "应该有清空操作的备份"
        assert has_delete_backup, "应该有永久删除操作的备份"
        
        print("✅ 操作前自动备份创建测试通过")
    
    def test_create_operation_logs_table(self):
        """测试创建操作日志表功能"""
        print("测试创建操作日志表功能...")
        
        # 删除操作日志表（如果存在）
        conn = sqlite3.connect(str(self.test_db_path))
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS operation_logs")
        conn.commit()
        conn.close()
        
        # 重新创建操作日志表
        self.safe_delete_manager.create_operation_logs_table()
        
        # 验证表已创建
        conn = sqlite3.connect(str(self.test_db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='operation_logs'")
        table_exists = cursor.fetchone() is not None
        conn.close()
        
        assert table_exists, "操作日志表应该已创建"
        
        print("✅ 创建操作日志表功能测试通过")

def run_safe_delete_manager_tests():
    """运行所有安全删除管理器测试"""
    print("🧪 开始安全删除管理器测试...")
    
    test_instance = TestSafeDeleteManager()
    
    tests = [
        ("获取数据统计功能", test_instance.test_get_data_statistics),
        ("清空数据功能（软删除）", test_instance.test_clear_all_data),
        ("永久删除功能（无确认码）", test_instance.test_permanent_delete_all_without_confirmation),
        ("永久删除功能（有确认码）", test_instance.test_permanent_delete_all_with_confirmation),
        ("从备份恢复数据功能", test_instance.test_restore_from_backup),
        ("操作日志记录功能", test_instance.test_operation_logs),
        ("操作前自动备份创建", test_instance.test_backup_creation_before_operations),
        ("创建操作日志表功能", test_instance.test_create_operation_logs_table)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"执行测试: {test_name}")
        print('='*50)
        
        try:
            test_instance.setup_method()
            test_func()
            test_instance.teardown_method()
            passed += 1
            
        except Exception as e:
            print(f"❌ {test_name} - 失败: {str(e)}")
            import traceback
            traceback.print_exc()
            try:
                test_instance.teardown_method()
            except:
                pass
    
    print(f"\n{'='*50}")
    print(f"安全删除管理器测试总结: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有安全删除管理器测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，请检查问题")
        return False

if __name__ == "__main__":
    success = run_safe_delete_manager_tests()
    sys.exit(0 if success else 1)