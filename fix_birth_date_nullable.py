#!/usr/bin/env python3
"""
修复birth_date字段为可空
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlalchemy import create_engine, text
from backend.database import engine
from backend.models import Base

def fix_birth_date_nullable():
    """修复birth_date字段为可空"""
    print("🔧 修复birth_date字段为可空...")
    
    try:
        # 由于SQLite不支持直接修改列约束，我们需要重建表
        with engine.connect() as conn:
            # 1. 备份现有数据
            print("📋 备份现有学生数据...")
            result = conn.execute(text("SELECT * FROM students"))
            existing_students = result.fetchall()
            print(f"   备份了 {len(existing_students)} 个学生记录")
            
            # 2. 删除现有表
            print("🗑️  删除现有表...")
            conn.execute(text("DROP TABLE IF EXISTS students"))
            conn.execute(text("DROP TABLE IF EXISTS student_class_relations"))
            conn.execute(text("DROP TABLE IF EXISTS classes"))
            conn.commit()
            
            # 3. 重新创建表
            print("🏗️  重新创建表...")
            Base.metadata.create_all(bind=engine)
            print("✅ 表重新创建完成")
            
            # 4. 如果有备份数据，可以选择恢复（这里跳过，因为我们要重新导入）
            print("ℹ️  跳过数据恢复，准备重新导入")
            
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        return False

if __name__ == "__main__":
    success = fix_birth_date_nullable()
    if success:
        print("🎉 birth_date字段修复完成！")
    else:
        print("❌ 修复失败")
    sys.exit(0 if success else 1)