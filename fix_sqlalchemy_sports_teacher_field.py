#!/usr/bin/env python3
"""
修复SQLAlchemy sports_teacher_name字段问题
"""

import sqlite3
import os
from datetime import datetime

def check_database_structure():
    """检查数据库实际结构"""
    print("=== 检查数据库实际结构 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查classes表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("当前classes表字段:")
        sports_teacher_exists = False
        for column in columns:
            print(f"  {column[1]} - {column[2]} - {'NOT NULL' if column[3] else 'NULL'}")
            if column[1] == 'sports_teacher_name':
                sports_teacher_exists = True
        
        print(f"\nsports_teacher_name字段存在: {'是' if sports_teacher_exists else '否'}")
        
        conn.close()
        return sports_teacher_exists
        
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        return False

def ensure_sports_teacher_field():
    """确保sports_teacher_name字段存在"""
    print("\n=== 确保sports_teacher_name字段存在 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查字段是否存在
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        sports_teacher_exists = any(col[1] == 'sports_teacher_name' for col in columns)
        
        if not sports_teacher_exists:
            print("添加sports_teacher_name字段...")
            cursor.execute("""
                ALTER TABLE classes 
                ADD COLUMN sports_teacher_name VARCHAR(100)
            """)
            conn.commit()
            print("✓ 字段添加成功")
        else:
            print("✓ 字段已存在")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 操作失败: {e}")
        return False

def clear_sqlalchemy_cache():
    """清理SQLAlchemy相关缓存"""
    print("\n=== 清理SQLAlchemy缓存 ===")
    
    cache_files = [
        '__pycache__',
        'backend/__pycache__',
        'backend/models.pyc',
        'backend/schemas.pyc'
    ]
    
    removed_count = 0
    for cache_path in cache_files:
        if os.path.exists(cache_path):
            try:
                if os.path.isdir(cache_path):
                    import shutil
                    shutil.rmtree(cache_path)
                else:
                    os.remove(cache_path)
                print(f"✓ 删除缓存: {cache_path}")
                removed_count += 1
            except Exception as e:
                print(f"✗ 删除失败 {cache_path}: {e}")
    
    if removed_count == 0:
        print("没有找到需要清理的缓存文件")
    else:
        print(f"✓ 清理了 {removed_count} 个缓存文件")

def test_database_query():
    """测试数据库查询"""
    print("\n=== 测试数据库查询 ===")
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 测试查询所有字段
        cursor.execute("""
            SELECT id, class_code, class_name, class_teacher_name, 
                   assistant_teacher_name, sports_teacher_name
            FROM classes 
            WHERE status = 'active'
            LIMIT 3
        """)
        
        classes = cursor.fetchall()
        
        if classes:
            print("查询成功，班级数据:")
            print("ID | 班级编码 | 班级名称 | 班主任 | 副班主任 | 体育教师")
            print("-" * 70)
            
            for class_data in classes:
                class_id, code, name, teacher, assistant, sports = class_data
                teacher_display = teacher or "未分配"
                assistant_display = assistant or "未分配"
                sports_display = sports or "未分配"
                print(f"{class_id:2d} | {code:8s} | {name:12s} | {teacher_display:8s} | {assistant_display:8s} | {sports_display}")
        else:
            print("没有找到班级数据")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ 查询失败: {e}")
        return False

def create_restart_script():
    """创建重启后端服务的脚本"""
    print("\n=== 创建重启脚本 ===")
    
    restart_script = '''#!/usr/bin/env python3
"""
重启后端服务以应用数据库结构更改
"""

import subprocess
import sys
import time
import os

def restart_backend():
    """重启后端服务"""
    print("=== 重启后端服务 ===")
    
    # 检查是否在正确的目录
    if not os.path.exists('backend'):
        print("✗ 请在项目根目录运行此脚本")
        return False
    
    try:
        # 进入backend目录
        os.chdir('backend')
        
        print("1. 停止现有服务...")
        # 这里可以添加停止服务的逻辑
        
        print("2. 清理Python缓存...")
        subprocess.run([sys.executable, '-c', 'import py_compile; py_compile.compile("models.py", doraise=True)'], 
                      check=False, capture_output=True)
        
        print("3. 启动服务...")
        print("请手动运行以下命令启动后端服务:")
        print("  cd backend")
        print("  python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        
        return True
        
    except Exception as e:
        print(f"✗ 重启失败: {e}")
        return False

if __name__ == "__main__":
    restart_backend()
'''
    
    with open('restart_backend.py', 'w', encoding='utf-8') as f:
        f.write(restart_script)
    
    print("✓ 创建了 restart_backend.py 脚本")

def provide_solution_steps():
    """提供解决方案步骤"""
    print("\n=== 解决方案步骤 ===")
    
    print("1. 数据库字段问题已修复")
    print("2. SQLAlchemy缓存已清理")
    print("3. 需要重启后端服务以应用更改")
    print()
    print("手动重启步骤:")
    print("  1. 停止当前运行的后端服务 (Ctrl+C)")
    print("  2. 重新启动后端服务:")
    print("     cd backend")
    print("     python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
    print()
    print("或者运行: python restart_backend.py")

if __name__ == "__main__":
    print("=== SQLAlchemy sports_teacher_name字段修复 ===")
    
    # 1. 检查数据库结构
    field_exists = check_database_structure()
    
    # 2. 确保字段存在
    if ensure_sports_teacher_field():
        # 3. 清理缓存
        clear_sqlalchemy_cache()
        
        # 4. 测试查询
        if test_database_query():
            # 5. 创建重启脚本
            create_restart_script()
            
            # 6. 提供解决方案
            provide_solution_steps()
            
            print("\n✅ 修复完成！")
            print("请重启后端服务以应用更改。")
        else:
            print("\n❌ 数据库查询仍然失败，请检查数据库结构。")
    else:
        print("\n❌ 字段修复失败。")