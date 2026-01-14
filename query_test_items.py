#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查询国家体质健康标准测试项目数据库
"""
import sqlite3
import json

def query_database():
    """查询数据库中的测试项目信息"""
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 查看所有表
    print("=" * 80)
    print("数据库中的所有表:")
    print("=" * 80)
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        print(f"  - {table[0]}")
    
    # 查找测试项目相关的表
    test_item_tables = [t[0] for t in tables if 'test' in t[0].lower() or 'item' in t[0].lower() or 'project' in t[0].lower()]
    
    print("\n" + "=" * 80)
    print("测试项目相关的表:")
    print("=" * 80)
    
    if test_item_tables:
        for table_name in test_item_tables:
            print(f"\n表名: {table_name}")
            print("-" * 80)
            
            # 查看表结构
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            print("表结构:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            # 查看数据
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 10")
            rows = cursor.fetchall()
            print(f"\n数据 (前10条):")
            if rows:
                col_names = [col[1] for col in columns]
                print(f"  {' | '.join(col_names)}")
                print("  " + "-" * 60)
                for row in rows:
                    print(f"  {' | '.join(str(v) for v in row)}")
            else:
                print("  (无数据)")
    else:
        print("未找到测试项目相关的表")
        print("\n尝试查找其他可能相关的表...")
        
        # 查看所有表的结构
        for table in tables:
            table_name = table[0]
            print(f"\n表名: {table_name}")
            print("-" * 80)
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
    
    conn.close()

if __name__ == "__main__":
    query_database()
