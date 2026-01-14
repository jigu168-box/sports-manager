#!/usr/bin/env python3
"""
创建国家标准版本管理数据库表
Create National Standards Version Management Database Tables

创建国家标准版本管理所需的数据库表结构
"""

import sys
import os
from sqlalchemy import create_engine

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine
from base import Base
from models_national_standards import (
    NationalStandardVersion,
    NationalStandardItem,
    StandardMigrationRecord,
    StandardCompatibilityMatrix,
    StandardChangeLog
)

def create_tables():
    """创建国家标准版本管理相关表"""
    try:
        print("开始创建国家标准版本管理数据库表...")
        
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        
        print("✓ 数据库表创建成功！")
        
        # 验证表是否创建成功
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        expected_tables = [
            'national_standard_versions',
            'national_standard_items',
            'standard_migration_records',
            'standard_compatibility_matrix',
            'standard_change_logs'
        ]
        
        created_tables = []
        for table in expected_tables:
            if table in tables:
                created_tables.append(table)
                print(f"✓ 表 {table} 创建成功")
            else:
                print(f"✗ 表 {table} 创建失败")
        
        print(f"\n总计创建 {len(created_tables)}/{len(expected_tables)} 个表")
        
        if len(created_tables) == len(expected_tables):
            print("🎉 所有国家标准版本管理表创建成功！")
            return True
        else:
            print("⚠️ 部分表创建失败")
            return False
        
    except Exception as e:
        print(f"✗ 创建数据库表失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_tables()
    sys.exit(0 if success else 1)