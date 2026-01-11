#!/usr/bin/env python3
"""
诊断数据库问题
"""

import sqlite3
import os
import glob

def find_database_files():
    """查找所有数据库文件"""
    
    print("🔍 查找数据库文件...")
    
    # 查找所有.db文件
    db_files = glob.glob('**/*.db', recursive=True)
    
    print(f"📁 找到 {len(db_files)} 个数据库文件:")
    for db_file in db_files:
        size = os.path.getsize(db_file)
        print(f"  - {db_file} ({size} bytes)")
    
    return db_files

def check_database_structure(db_path):
    """检查数据库结构"""
    
    print(f"\n🔍 检查数据库: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📋 表列表 ({len(tables)} 个表):")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查classes表
        if ('classes',) in tables:
            print(f"\n📋 classes表结构:")
            cursor.execute("PRAGMA table_info(classes)")
            columns = cursor.fetchall()
            
            has_sports_teacher = False
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
                if col[1] == 'sports_teacher_name':
                    has_sports_teacher = True
            
            if has_sports_teacher:
                print("  ✅ sports_teacher_name字段存在")
                
                # 测试查询
                try:
                    cursor.execute("SELECT id, class_name, sports_teacher_name FROM classes LIMIT 3")
                    results = cursor.fetchall()
                    print(f"  ✅ 查询测试成功 ({len(results)} 条记录)")
                    for row in results:
                        print(f"    ID: {row[0]}, 班级: {row[1]}, 体育教师: {row[2]}")
                except Exception as e:
                    print(f"  ❌ 查询测试失败: {e}")
            else:
                print("  ❌ sports_teacher_name字段不存在")
        else:
            print("  ❌ classes表不存在")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")

def check_backend_database_path():
    """检查后端使用的数据库路径"""
    
    print("\n🔍 检查后端数据库配置...")
    
    # 检查backend目录中的配置
    config_files = [
        'backend/main.py',
        'backend/database.py',
        'backend/config.py',
        'backend/models.py'
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"📄 检查文件: {config_file}")
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 查找数据库相关配置
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if 'sqlite' in line.lower() or '.db' in line.lower():
                        print(f"  第{i+1}行: {line.strip()}")
                        
            except Exception as e:
                print(f"  ❌ 读取失败: {e}")

def create_missing_field():
    """在所有数据库文件中创建缺失的字段"""
    
    print("\n🔧 在所有数据库中添加sports_teacher_name字段...")
    
    db_files = find_database_files()
    
    for db_file in db_files:
        if db_file.endswith('.db'):
            print(f"\n处理数据库: {db_file}")
            
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                
                # 检查是否有classes表
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='classes'")
                if cursor.fetchone():
                    
                    # 检查是否已有sports_teacher_name字段
                    cursor.execute("PRAGMA table_info(classes)")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    if 'sports_teacher_name' not in columns:
                        print(f"  ➕ 添加sports_teacher_name字段...")
                        cursor.execute("ALTER TABLE classes ADD COLUMN sports_teacher_name VARCHAR(100)")
                        conn.commit()
                        print(f"  ✅ 字段添加成功")
                    else:
                        print(f"  ✅ 字段已存在")
                else:
                    print(f"  ⚠️  没有classes表")
                
                conn.close()
                
            except Exception as e:
                print(f"  ❌ 处理失败: {e}")

def main():
    """主函数"""
    
    print("=" * 60)
    print("🔍 诊断数据库问题")
    print("=" * 60)
    
    # 步骤1: 查找数据库文件
    db_files = find_database_files()
    
    # 步骤2: 检查每个数据库的结构
    for db_file in db_files:
        check_database_structure(db_file)
    
    # 步骤3: 检查后端配置
    check_backend_database_path()
    
    # 步骤4: 修复所有数据库
    create_missing_field()
    
    print("\n" + "=" * 60)
    print("✅ 诊断完成!")
    print("💡 建议:")
    print("   1. 重启后端服务")
    print("   2. 清理浏览器缓存")
    print("   3. 测试班级管理功能")
    print("=" * 60)

if __name__ == "__main__":
    main()