#!/usr/bin/env python3
"""
修复classroom字段问题
解决SQLAlchemy模型与数据库不同步的问题
"""

import sqlite3
import os
import sys

def check_database_field():
    """检查数据库中classroom字段是否存在"""
    print("🔍 检查数据库中classroom字段...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 检查表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        classroom_exists = False
        for column in columns:
            if column[1] == 'classroom':
                classroom_exists = True
                print(f"✅ 数据库中classroom字段存在: {column}")
                break
        
        if not classroom_exists:
            print("❌ 数据库中classroom字段不存在")
            return False
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 检查数据库失败: {e}")
        return False

def recreate_table_with_classroom():
    """重新创建表，确保包含classroom字段"""
    print("\n🔧 重新创建classes表...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 1. 备份现有数据
        print("📋 备份现有数据...")
        cursor.execute("""
            CREATE TABLE classes_backup AS 
            SELECT * FROM classes
        """)
        
        # 2. 删除原表
        print("🗑️ 删除原表...")
        cursor.execute("DROP TABLE classes")
        
        # 3. 创建新表（包含所有字段）
        print("🏗️ 创建新表...")
        cursor.execute("""
            CREATE TABLE classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name VARCHAR(100) NOT NULL,
                class_code VARCHAR(5) UNIQUE,
                grade VARCHAR(20) NOT NULL,
                grade_code VARCHAR(2) NOT NULL,
                academic_year VARCHAR(20) NOT NULL,
                class_teacher_id INTEGER,
                class_teacher_name VARCHAR(100),
                assistant_teacher_name VARCHAR(100),
                classroom VARCHAR(100),
                max_student_count INTEGER DEFAULT 60,
                current_student_count INTEGER DEFAULT 0,
                school_id INTEGER,
                status VARCHAR(11) DEFAULT 'active',
                start_date DATE NOT NULL,
                end_date DATE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (class_teacher_id) REFERENCES users(id),
                FOREIGN KEY (school_id) REFERENCES schools(id)
            )
        """)
        
        # 4. 恢复数据（处理缺失的classroom字段）
        print("📥 恢复数据...")
        
        # 检查备份表是否有classroom字段
        cursor.execute("PRAGMA table_info(classes_backup)")
        backup_columns = [col[1] for col in cursor.fetchall()]
        
        if 'classroom' in backup_columns:
            # 备份表有classroom字段，直接复制
            cursor.execute("""
                INSERT INTO classes 
                SELECT * FROM classes_backup
            """)
        else:
            # 备份表没有classroom字段，需要手动指定列
            cursor.execute("""
                INSERT INTO classes (
                    id, class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_id, class_teacher_name, assistant_teacher_name,
                    max_student_count, current_student_count, school_id, status,
                    start_date, end_date, created_at, updated_at
                )
                SELECT 
                    id, class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_id, class_teacher_name, assistant_teacher_name,
                    max_student_count, current_student_count, school_id, status,
                    start_date, end_date, created_at, updated_at
                FROM classes_backup
            """)
        
        # 5. 删除备份表
        print("🧹 清理备份表...")
        cursor.execute("DROP TABLE classes_backup")
        
        # 6. 验证新表结构
        print("✅ 验证新表结构...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("📋 新表字段:")
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            print(f"   {name:20s} | {type_:15s} | {'NOT NULL' if notnull else 'NULL':8s}")
        
        # 7. 检查数据完整性
        cursor.execute("SELECT COUNT(*) FROM classes")
        count = cursor.fetchone()[0]
        print(f"📊 恢复数据条数: {count}")
        
        conn.commit()
        conn.close()
        
        print("✅ 表重建完成!")
        return True
        
    except Exception as e:
        print(f"❌ 重建表失败: {e}")
        try:
            # 尝试恢复备份
            cursor.execute("DROP TABLE IF EXISTS classes")
            cursor.execute("ALTER TABLE classes_backup RENAME TO classes")
            conn.commit()
            print("🔄 已恢复备份数据")
        except:
            pass
        return False

def update_model_compatibility():
    """更新模型兼容性"""
    print("\n🔧 更新模型兼容性...")
    
    # 创建一个临时的模型验证脚本
    validation_script = """
import sys
sys.path.append('backend')

try:
    from models import Class
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    # 创建数据库连接
    engine = create_engine('sqlite:///sports_teaching.db')
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # 尝试查询一个班级（测试模型是否正常）
    class_obj = session.query(Class).first()
    
    if class_obj:
        print("✅ 模型验证成功")
        print(f"   班级名称: {class_obj.class_name}")
        print(f"   教室字段: {getattr(class_obj, 'classroom', 'None')}")
    else:
        print("⚠️ 数据库中没有班级数据")
    
    session.close()
    
except Exception as e:
    print(f"❌ 模型验证失败: {e}")
    sys.exit(1)
"""
    
    # 写入临时文件
    with open("temp_model_validation.py", "w", encoding="utf-8") as f:
        f.write(validation_script)
    
    # 执行验证
    import subprocess
    try:
        result = subprocess.run([sys.executable, "temp_model_validation.py"], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ 模型验证通过")
            print(result.stdout)
        else:
            print("❌ 模型验证失败")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ 模型验证超时")
        return False
    except Exception as e:
        print(f"❌ 执行验证失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists("temp_model_validation.py"):
            os.remove("temp_model_validation.py")
    
    return True

def create_migration_script():
    """创建数据库迁移脚本"""
    print("\n📝 创建数据库迁移脚本...")
    
    migration_script = """#!/usr/bin/env python3
'''
数据库迁移脚本 - 添加classroom字段
'''

import sqlite3
import os
from datetime import datetime

def migrate_database():
    if not os.path.exists('sports_teaching.db'):
        print("数据库文件不存在")
        return False
    
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查classroom字段是否存在
        cursor.execute("PRAGMA table_info(classes)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'classroom' not in columns:
            print("添加classroom字段...")
            cursor.execute("ALTER TABLE classes ADD COLUMN classroom VARCHAR(100)")
            conn.commit()
            print("✅ classroom字段添加成功")
        else:
            print("✅ classroom字段已存在")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False

if __name__ == "__main__":
    print(f"开始数据库迁移 - {datetime.now()}")
    if migrate_database():
        print("✅ 迁移完成")
    else:
        print("❌ 迁移失败")
"""
    
    with open("migrate_classroom_field.py", "w", encoding="utf-8") as f:
        f.write(migration_script)
    
    print("✅ 迁移脚本已创建: migrate_classroom_field.py")

def provide_restart_instructions():
    """提供重启说明"""
    print("\n📋 后续操作说明:")
    print("1. 🔄 重启后端服务")
    print("   - 如果使用开发服务器: Ctrl+C 停止，然后重新启动")
    print("   - 如果使用生产服务器: 重启相应的服务")
    print()
    print("2. 🧹 清理SQLAlchemy缓存")
    print("   - 删除 __pycache__ 目录")
    print("   - 删除 .pyc 文件")
    print()
    print("3. ✅ 验证修复")
    print("   - 访问班级管理页面")
    print("   - 尝试编辑班级信息")
    print("   - 确认教室字段可以编辑")

if __name__ == "__main__":
    print("🚀 修复classroom字段问题")
    print("=" * 50)
    
    try:
        # 1. 检查数据库字段
        if not check_database_field():
            print("❌ 数据库中缺少classroom字段，需要先运行迁移")
            exit(1)
        
        # 2. 重建表确保结构正确
        if not recreate_table_with_classroom():
            print("❌ 表重建失败")
            exit(1)
        
        # 3. 验证模型兼容性
        if not update_model_compatibility():
            print("⚠️ 模型验证失败，可能需要重启后端服务")
        
        # 4. 创建迁移脚本
        create_migration_script()
        
        # 5. 提供重启说明
        provide_restart_instructions()
        
        print("\n" + "=" * 50)
        print("✅ 修复脚本执行完成!")
        print("\n🎯 关键步骤:")
        print("1. ✅ 数据库表结构已更新")
        print("2. ✅ classroom字段已确保存在")
        print("3. ⚠️ 需要重启后端服务以加载新模型")
        print("4. ✅ 迁移脚本已准备好")
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        exit(1)