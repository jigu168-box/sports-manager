#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查系统中的数据库文件和配置
"""

import os
import sqlite3
import glob
from pathlib import Path

def find_database_files():
    """查找所有可能的数据库文件"""
    print("🔍 搜索数据库文件...")
    
    # 搜索模式
    patterns = [
        "*.db",
        "*.sqlite",
        "*.sqlite3",
        "**/*.db",
        "**/*.sqlite",
        "**/*.sqlite3"
    ]
    
    db_files = []
    for pattern in patterns:
        files = glob.glob(pattern, recursive=True)
        db_files.extend(files)
    
    # 去重并排序
    db_files = sorted(list(set(db_files)))
    
    print(f"📁 找到 {len(db_files)} 个数据库文件:")
    for i, db_file in enumerate(db_files, 1):
        size = os.path.getsize(db_file) if os.path.exists(db_file) else 0
        print(f"  {i}. {db_file} ({size:,} bytes)")
    
    return db_files

def check_database_content(db_path):
    """检查数据库内容"""
    print(f"\n📊 检查数据库: {db_path}")
    
    if not os.path.exists(db_path):
        print("❌ 文件不存在")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📋 表数量: {len(tables)}")
        
        for table_name, in tables:
            if table_name.startswith('sqlite_'):
                continue
                
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"  📊 {table_name}: {count} 条记录")
                
                # 如果是学生表，显示更多详情
                if table_name == 'students':
                    cursor.execute("SELECT status, COUNT(*) FROM students GROUP BY status")
                    status_counts = cursor.fetchall()
                    for status, count in status_counts:
                        print(f"    - {status}: {count} 人")
                
                # 如果是班级表，显示更多详情
                elif table_name == 'classes':
                    cursor.execute("SELECT grade_code, COUNT(*) FROM classes GROUP BY grade_code")
                    grade_counts = cursor.fetchall()
                    for grade, count in grade_counts:
                        print(f"    - 年级 {grade}: {count} 个班级")
                        
            except Exception as e:
                print(f"  ❌ 查询 {table_name} 失败: {str(e)}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 连接数据库失败: {str(e)}")

def check_database_config():
    """检查数据库配置"""
    print("\n🔧 检查数据库配置...")
    
    # 检查后端配置文件
    config_files = [
        "backend/database.py",
        "backend/config.py", 
        "backend/simple_fastapi.py",
        "database.py",
        ".env",
        ".env.development"
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"\n📄 检查配置文件: {config_file}")
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 查找数据库相关配置
                lines = content.split('\n')
                for i, line in enumerate(lines, 1):
                    if any(keyword in line.lower() for keyword in ['database', 'db_url', 'sqlite', '.db']):
                        if not line.strip().startswith('#'):  # 忽略注释行
                            print(f"  第{i}行: {line.strip()}")
                            
            except Exception as e:
                print(f"  ❌ 读取失败: {str(e)}")

def check_backend_imports():
    """检查后端导入的数据库模块"""
    print("\n🔍 检查后端数据库导入...")
    
    backend_files = [
        "backend/simple_fastapi.py",
        "backend/database.py",
        "backend/models.py"
    ]
    
    for backend_file in backend_files:
        if os.path.exists(backend_file):
            print(f"\n📄 检查: {backend_file}")
            try:
                with open(backend_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 查找数据库URL定义
                lines = content.split('\n')
                for i, line in enumerate(lines, 1):
                    if 'DATABASE_URL' in line or 'sqlite:///' in line or '.db' in line:
                        if not line.strip().startswith('#'):
                            print(f"  第{i}行: {line.strip()}")
                            
            except Exception as e:
                print(f"  ❌ 读取失败: {str(e)}")

def main():
    print("🗄️  数据库诊断工具")
    print("=" * 60)
    
    # 1. 查找所有数据库文件
    db_files = find_database_files()
    
    # 2. 检查每个数据库的内容
    for db_file in db_files:
        check_database_content(db_file)
    
    # 3. 检查配置文件
    check_database_config()
    
    # 4. 检查后端导入
    check_backend_imports()
    
    print("\n" + "=" * 60)
    print("🎯 诊断建议:")
    
    if len(db_files) > 1:
        print("⚠️  发现多个数据库文件，可能存在数据混乱")
        print("💡 建议：")
        print("   1. 确认哪个是主数据库文件")
        print("   2. 检查V1和V2 API是否连接到同一个数据库")
        print("   3. 统一数据库配置")
    
    if len(db_files) == 0:
        print("❌ 未找到数据库文件")
        print("💡 建议：检查数据库是否正确初始化")
    
    print("\n✅ 诊断完成")

if __name__ == "__main__":
    main()