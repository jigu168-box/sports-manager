# 数据库管理器演示脚本
# Database Manager Demo Script

import os
import tempfile
import shutil
import sqlite3
from database_manager import DatabaseManager

def create_demo_database(path: str, table_name: str, data: list):
    """创建演示数据库"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    
    # 创建表
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id INTEGER PRIMARY KEY,
            name TEXT,
            value INTEGER
        )
    """)
    
    # 插入数据
    for item in data:
        cursor.execute(f"INSERT INTO {table_name} (name, value) VALUES (?, ?)", item)
    
    conn.commit()
    conn.close()

def demo_multiple_database_merge():
    """演示多数据库合并功能"""
    print("🔄 数据库管理器多数据库合并演示")
    print("=" * 50)
    
    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    
    try:
        # 创建多个数据库文件
        main_db = os.path.join(temp_dir, "sports_teaching.db")
        db1 = os.path.join(temp_dir, "sports-api", "sports_teaching.db")
        db2 = os.path.join(temp_dir, "backup", "sports_teaching.db")
        
        print(f"📁 创建测试数据库文件:")
        print(f"   主数据库: {main_db}")
        print(f"   后端数据库: {db1}")
        print(f"   备份数据库: {db2}")
        
        # 创建数据库内容
        create_demo_database(main_db, "students", [("张三", 85), ("李四", 92)])
        create_demo_database(db1, "classes", [("一年级1班", 30), ("二年级1班", 28)])
        create_demo_database(db2, "teachers", [("王老师", 101), ("刘老师", 102)])
        
        print("\n📊 数据库内容:")
        
        # 显示各数据库内容
        for db_path, desc in [(main_db, "主数据库"), (db1, "后端数据库"), (db2, "备份数据库")]:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"   {desc}: {[t[0] for t in tables]}")
            conn.close()
        
        # 创建数据库管理器
        print(f"\n🔧 初始化数据库管理器...")
        db_manager = DatabaseManager(main_db)
        
        # 验证多数据库检测
        validation = db_manager.validate_single_database()
        print(f"   发现数据库文件: {len(validation['database_files'])} 个")
        print(f"   多数据库状态: {validation['multiple_databases']}")
        
        # 初始化数据库（会自动合并）
        success = db_manager.initialize_database()
        print(f"   初始化结果: {'成功' if success else '失败'}")
        
        # 检查合并结果
        print(f"\n✅ 合并后的主数据库内容:")
        conn = sqlite3.connect(main_db)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        for table_name, in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"   表 {table_name}: {count} 条记录")
        
        conn.close()
        
        # 显示操作日志
        print(f"\n📝 操作日志:")
        logs = db_manager.get_operation_logs()
        for log in logs[-3:]:  # 显示最近3条日志
            print(f"   [{log['operation']}] {log['message']}")
        
        # 健康检查
        health = db_manager.health_check()
        print(f"\n🏥 健康检查: {'通过' if health['healthy'] else '失败'}")
        
        print(f"\n🎉 演示完成！")
        
    finally:
        # 清理临时文件
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

def demo_database_operations():
    """演示数据库操作功能"""
    print("\n🔧 数据库操作演示")
    print("=" * 50)
    
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "operations_demo.db")
    
    try:
        db_manager = DatabaseManager(db_path)
        db_manager.initialize_database()
        
        # 演示带日志的操作执行
        def sample_operation(x, y):
            return x * y
        
        result = db_manager.execute_with_logging(
            "SAMPLE_CALCULATION",
            sample_operation,
            10, 20
        )
        
        print(f"   操作结果: {result}")
        
        # 获取数据库信息
        info = db_manager.get_database_info()
        print(f"   数据库大小: {info['database_size']} 字节")
        print(f"   表数量: {info['table_count']}")
        
        print("✅ 操作演示完成")
        
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    demo_multiple_database_merge()
    demo_database_operations()