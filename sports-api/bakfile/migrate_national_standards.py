#!/usr/bin/env python3
"""
数据库结构迁移脚本
为国家标准项目表添加min_value和max_value字段
"""

import sqlite3
import sys
from pathlib import Path

def migrate_database(db_path: str):
    """迁移数据库结构"""
    print(f"开始迁移数据库: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. 检查当前表结构
        cursor.execute("PRAGMA table_info(national_standard_items)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"当前national_standard_items表字段: {column_names}")
        
        # 2. 检查是否需要添加新字段
        if 'min_value' not in column_names:
            print("添加 min_value 字段...")
            cursor.execute("ALTER TABLE national_standard_items ADD COLUMN min_value REAL")
        
        if 'max_value' not in column_names:
            print("添加 max_value 字段...")
            cursor.execute("ALTER TABLE national_standard_items ADD COLUMN max_value REAL")
        
        conn.commit()
        print(f"✅ {db_path} 迁移成功")
        
    except Exception as e:
        print(f"❌ {db_path} 迁移失败: {e}")
        conn.rollback()
    finally:
        conn.close()

def main():
    """主函数"""
    print("国家标准项目表结构迁移工具")
    print("=" * 50)
    
    # 迁移所有数据库文件
    db_files = [
        "sports_teaching.db"
    ]
    
    for db_file in db_files:
        if Path(db_file).exists():
            try:
                migrate_database(db_file)
            except Exception as e:
                print(f"❌ {db_file} 迁移失败: {e}")
        else:
            print(f"⚠️  {db_file} 文件不存在，跳过")
    
    print("\n" + "=" * 50)
    print("迁移完成!")

if __name__ == "__main__":
    main()
