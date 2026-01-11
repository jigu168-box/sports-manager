#!/usr/bin/env python3
"""
调试FastAPI应用使用的数据库
"""

import sys
from pathlib import Path

# 添加backend目录到路径
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def check_fastapi_database():
    """检查FastAPI应用的数据库配置"""
    print("🔍 检查FastAPI数据库配置")
    print("=" * 40)
    
    try:
        # 导入配置
        from config import settings
        print(f"数据库URL: {settings.database_url}")
        print(f"调试模式: {settings.debug}")
        print(f"环境: {settings.environment}")
        
        # 导入数据库引擎
        from database import engine
        print(f"数据库引擎: {engine.url}")
        
        # 测试连接
        from sqlalchemy import text
        with engine.connect() as conn:
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='schools'"))
            table_exists = result.fetchone() is not None
            print(f"schools表存在: {table_exists}")
            
            if table_exists:
                # 检查表结构
                result = conn.execute(text("PRAGMA table_info(schools)"))
                columns = result.fetchall()
                column_names = [col[1] for col in columns]
                print(f"表字段: {column_names}")
                
                has_school_level = 'school_level' in column_names
                print(f"school_level字段存在: {has_school_level}")
                
                if has_school_level:
                    # 查询数据
                    result = conn.execute(text("SELECT id, school_name, school_level FROM schools LIMIT 1"))
                    row = result.fetchone()
                    if row:
                        print(f"示例数据: ID={row[0]}, 名称={row[1]}, 类型={row[2]}")
        
        return True
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        return False

def test_model_import():
    """测试模型导入"""
    print("\n🔍 测试模型导入")
    print("=" * 40)
    
    try:
        from models import School
        from sqlalchemy import inspect
        
        # 检查模型字段
        mapper = inspect(School)
        columns = [col.key for col in mapper.columns]
        print(f"School模型字段: {columns}")
        
        has_school_level = 'school_level' in columns
        print(f"模型中有school_level: {has_school_level}")
        
        return has_school_level
        
    except Exception as e:
        print(f"❌ 模型导入失败: {e}")
        return False

if __name__ == "__main__":
    db_ok = check_fastapi_database()
    model_ok = test_model_import()
    
    if db_ok and model_ok:
        print("\n✅ 数据库和模型都正常")
    else:
        print("\n❌ 存在问题需要修复")