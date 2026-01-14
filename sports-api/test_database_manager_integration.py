# 数据库管理器集成测试
# Database Manager Integration Test

import os
import tempfile
import shutil
from database_manager import DatabaseManager, get_db_manager
from models import Base, Student, Class, User
from sqlalchemy import text

def test_database_manager_integration():
    """测试数据库管理器与现有系统的集成"""
    
    # 创建临时数据库
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "integration_test.db")
    
    try:
        # 创建数据库管理器
        db_manager = DatabaseManager(db_path)
        
        # 初始化数据库
        success = db_manager.initialize_database()
        assert success, "数据库初始化应该成功"
        
        # 验证数据库文件存在
        assert os.path.exists(db_path), "数据库文件应该存在"
        
        # 创建表结构
        Base.metadata.create_all(bind=db_manager.engine)
        
        # 测试会话获取
        session = db_manager.get_session()
        assert session is not None, "应该能够获取数据库会话"
        
        # 测试基本查询
        result = session.execute(text("SELECT 1")).fetchone()
        assert result[0] == 1, "基本查询应该成功"
        
        session.close()
        
        # 测试健康检查
        health = db_manager.health_check()
        assert health["healthy"], f"健康检查应该通过: {health}"
        
        # 测试数据库信息
        info = db_manager.get_database_info()
        assert info["database_exists"], "数据库应该存在"
        assert info["table_count"] >= 0, "表数量应该非负"
        
        print("✅ 数据库管理器集成测试通过")
        
    finally:
        # 清理临时文件
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    test_database_manager_integration()