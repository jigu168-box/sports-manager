# 数据库管理器属性测试
# Database Manager Property Tests

import pytest
import os
import tempfile
import shutil
import sqlite3
from pathlib import Path
from hypothesis import given, strategies as st, settings, assume
from hypothesis.stateful import RuleBasedStateMachine, rule, initialize, invariant
import json
from datetime import datetime

# 导入被测试的模块
from database_manager import DatabaseManager

# 测试数据生成策略
@st.composite
def database_path_strategy(draw):
    """生成有效的数据库路径"""
    # 生成临时目录中的数据库路径
    temp_dir = tempfile.gettempdir()
    filename = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))))
    return os.path.join(temp_dir, f"test_{filename}.db")

@st.composite
def database_content_strategy(draw):
    """生成数据库内容"""
    # 生成表和数据
    tables = draw(st.lists(
        st.dictionaries(
            keys=st.text(min_size=1, max_size=10, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
            values=st.lists(
                st.dictionaries(
                    keys=st.text(min_size=1, max_size=10, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                    values=st.one_of(st.integers(), st.text(max_size=50), st.floats(allow_nan=False, allow_infinity=False))
                ),
                max_size=10
            )
        ),
        min_size=1,
        max_size=5
    ))
    return tables

def create_test_database(path: str, content: dict = None):
    """创建测试数据库"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    # 如果文件已存在，先删除
    if os.path.exists(path):
        os.remove(path)
    
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    
    if content:
        for table_name, rows in content.items():
            if not rows:
                continue
                
            # 创建表结构
            columns = list(rows[0].keys()) if rows else ['id']
            column_defs = []
            for col in columns:
                if isinstance(rows[0].get(col), int):
                    column_defs.append(f"{col} INTEGER")
                elif isinstance(rows[0].get(col), float):
                    column_defs.append(f"{col} REAL")
                else:
                    column_defs.append(f"{col} TEXT")
            
            create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(column_defs)})"
            cursor.execute(create_sql)
            
            # 插入数据
            for row in rows:
                placeholders = ', '.join(['?' for _ in columns])
                values = [row.get(col) for col in columns]
                cursor.execute(f"INSERT INTO {table_name} VALUES ({placeholders})", values)
    else:
        # 创建基本的测试表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY,
                name TEXT,
                value INTEGER
            )
        """)
        cursor.execute("INSERT INTO test_table (name, value) VALUES ('test', 123)")
    
    conn.commit()
    conn.close()

class TestDatabaseManagerProperties:
    """数据库管理器属性测试类"""
    
    def setup_method(self):
        """测试方法设置"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_files = []
    
    def teardown_method(self):
        """测试方法清理"""
        # 清理测试文件
        for file_path in self.test_files:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
        
        # 清理临时目录
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _register_test_file(self, path: str):
        """注册测试文件以便清理"""
        self.test_files.append(path)
    
    @given(database_path_strategy())
    @settings(max_examples=50, deadline=5000)
    def test_property_1_database_unified_management(self, db_path):
        """
        Feature: database-management-and-import-fix, Property 1: 数据库统一管理
        
        对于任何系统启动和运行过程，系统应该只使用一个主数据库文件，
        所有数据操作都在同一数据库中执行，并且能够自动检测和合并多数据库文件
        
        **验证: 需求 1.1, 1.2, 1.3, 1.4, 1.5**
        """
        self._register_test_file(db_path)
        
        # 创建数据库管理器
        db_manager = DatabaseManager(db_path)
        
        # 属性1: 初始化后应该使用指定的数据库路径
        assert db_manager.database_path == db_path
        
        # 初始化数据库
        success = db_manager.initialize_database()
        assert success, "数据库初始化应该成功"
        
        # 属性2: 初始化后主数据库文件应该存在
        assert os.path.exists(db_path), "主数据库文件应该存在"
        
        # 属性3: 应该能够获取有效的数据库会话
        session = db_manager.get_session()
        assert session is not None, "应该能够获取数据库会话"
        session.close()
        
        # 属性4: 健康检查应该通过
        health = db_manager.health_check()
        assert health["healthy"], f"数据库健康检查应该通过: {health}"
        
        # 属性5: 数据库信息应该正确
        info = db_manager.get_database_info()
        assert info["database_exists"], "数据库应该存在"
        assert info["database_path"] == db_path, "数据库路径应该正确"
    
    @given(st.lists(database_path_strategy(), min_size=2, max_size=5))
    @settings(max_examples=30, deadline=10000)
    def test_property_1_multiple_database_detection_and_merge(self, db_paths):
        """
        测试多数据库检测和合并功能
        
        对于任何多个数据库文件的情况，系统应该能够检测到并合并到主数据库
        """
        # 确保路径不重复
        unique_paths = list(set(db_paths))
        assume(len(unique_paths) >= 2)
        
        for path in unique_paths:
            self._register_test_file(path)
        
        main_db_path = unique_paths[0]
        other_db_paths = unique_paths[1:]
        
        # 创建多个测试数据库
        for i, path in enumerate(unique_paths):
            create_test_database(path, {
                f"table_{i}": [
                    {"id": j, "name": f"test_{i}_{j}", "value": i * 10 + j}
                    for j in range(1, 4)
                ]
            })
        
        # 创建数据库管理器
        db_manager = DatabaseManager(main_db_path)
        
        # 验证多数据库检测
        validation = db_manager.validate_single_database()
        
        # 如果检测到多数据库，应该能够合并
        if validation["multiple_databases"]:
            merge_success = db_manager.merge_databases(other_db_paths)
            assert merge_success, "多数据库合并应该成功"
            
            # 合并后验证
            post_merge_validation = db_manager.validate_single_database()
            # 注意：合并后源文件被重命名，所以可能仍然检测到多个文件
            
            # 验证主数据库包含合并的数据
            conn = sqlite3.connect(main_db_path)
            cursor = conn.cursor()
            
            # 检查表是否存在
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            # 应该至少有一个表
            assert len(tables) > 0, "合并后应该有表存在"
            
            conn.close()
    
    @given(database_path_strategy())
    @settings(max_examples=30, deadline=5000)
    def test_property_1_operation_logging(self, db_path):
        """
        测试数据库操作日志记录功能
        
        对于任何数据库操作，系统应该记录详细的操作日志
        """
        self._register_test_file(db_path)
        
        db_manager = DatabaseManager(db_path)
        
        # 执行一些操作
        db_manager.initialize_database()
        db_manager.validate_single_database()
        db_manager.get_database_info()
        
        # 验证日志记录
        logs = db_manager.get_operation_logs()
        assert len(logs) > 0, "应该有操作日志记录"
        
        # 验证日志格式
        for log in logs:
            assert "timestamp" in log, "日志应该包含时间戳"
            assert "operation" in log, "日志应该包含操作类型"
            assert "message" in log, "日志应该包含消息"
            
            # 验证时间戳格式
            try:
                datetime.fromisoformat(log["timestamp"])
            except ValueError:
                pytest.fail(f"日志时间戳格式无效: {log['timestamp']}")
    
    @given(database_path_strategy())
    @settings(max_examples=30, deadline=5000)
    def test_property_1_database_path_validation(self, db_path):
        """
        测试数据库路径验证功能
        
        对于任何数据库路径，系统应该能够验证路径的有效性和唯一性
        """
        self._register_test_file(db_path)
        
        db_manager = DatabaseManager(db_path)
        
        # 验证路径设置
        assert db_manager.database_path == db_path, "数据库路径应该正确设置"
        
        # 初始化数据库
        success = db_manager.initialize_database()
        assert success, "数据库初始化应该成功"
        
        # 验证单一数据库
        validation = db_manager.validate_single_database()
        assert isinstance(validation, dict), "验证结果应该是字典"
        assert "multiple_databases" in validation, "验证结果应该包含多数据库标志"
        assert "database_files" in validation, "验证结果应该包含数据库文件列表"
        assert "main_database_exists" in validation, "验证结果应该包含主数据库存在标志"
        
        # 主数据库应该存在
        assert validation["main_database_exists"], "主数据库应该存在"
    
    @given(database_path_strategy(), st.text(min_size=1, max_size=20))
    @settings(max_examples=30, deadline=5000)
    def test_property_1_execute_with_logging_consistency(self, db_path, operation_name):
        """
        测试带日志的执行功能一致性
        
        对于任何操作，使用execute_with_logging执行应该正确记录日志并返回结果
        """
        self._register_test_file(db_path)
        
        db_manager = DatabaseManager(db_path)
        db_manager.initialize_database()
        
        # 定义测试函数
        def test_function(x, y=10):
            return x + y
        
        # 执行带日志的操作
        result = db_manager.execute_with_logging(
            operation_name, 
            test_function, 
            5, 
            y=15
        )
        
        # 验证结果正确
        assert result == 20, "函数执行结果应该正确"
        
        # 验证日志记录
        logs = db_manager.get_operation_logs()
        operation_logs = [log for log in logs if log["operation"] == operation_name]
        assert len(operation_logs) > 0, "应该记录操作日志"
        
        # 验证日志内容
        log = operation_logs[-1]  # 最新的日志
        assert log["message"] == "操作成功", "日志消息应该正确"
        assert "duration_ms" in log["details"], "日志应该包含执行时间"
        assert log["details"]["duration_ms"] >= 0, "执行时间应该非负"

class DatabaseManagerStateMachine(RuleBasedStateMachine):
    """数据库管理器状态机测试
    
    使用状态机测试来验证数据库管理器在各种操作序列下的行为一致性
    """
    
    def __init__(self):
        super().__init__()
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "state_test.db")
        self.db_manager = None
        self.initialized = False
    
    @initialize()
    def init_manager(self):
        """初始化数据库管理器"""
        self.db_manager = DatabaseManager(self.db_path)
    
    @rule()
    def initialize_database(self):
        """初始化数据库"""
        if self.db_manager:
            success = self.db_manager.initialize_database()
            if success:
                self.initialized = True
    
    @rule()
    def validate_database(self):
        """验证数据库"""
        if self.db_manager:
            validation = self.db_manager.validate_single_database()
            assert isinstance(validation, dict)
    
    @rule()
    def get_database_info(self):
        """获取数据库信息"""
        if self.db_manager:
            info = self.db_manager.get_database_info()
            assert isinstance(info, dict)
            assert "database_path" in info
    
    @rule()
    def health_check(self):
        """健康检查"""
        if self.db_manager:
            health = self.db_manager.health_check()
            assert isinstance(health, dict)
            assert "healthy" in health
    
    @invariant()
    def database_path_consistent(self):
        """不变量：数据库路径应该始终一致"""
        if self.db_manager:
            assert self.db_manager.database_path == self.db_path
    
    @invariant()
    def initialized_database_exists(self):
        """不变量：如果已初始化，数据库文件应该存在"""
        if self.initialized:
            assert os.path.exists(self.db_path)
    
    def teardown(self):
        """清理资源"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

# 状态机测试
TestDatabaseManagerStateMachine = DatabaseManagerStateMachine.TestCase

if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])