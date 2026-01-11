#!/usr/bin/env python3
"""
修复数据库 - 添加缺失的class_code字段
"""

import sqlite3
import sys
from pathlib import Path

def check_and_fix_database():
    """检查并修复数据库"""
    
    db_path = "sports_teaching.db"
    
    if not Path(db_path).exists():
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 检查数据库表结构...")
        
        # 检查classes表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("\n📋 当前classes表字段:")
        column_names = []
        for col in columns:
            column_names.append(col[1])
            print(f"  - {col[1]} ({col[2]})")
        
        # 检查是否有class_code字段
        if 'class_code' not in column_names:
            print("\n⚠️  缺少class_code字段，正在添加...")
            
            # 添加class_code字段
            cursor.execute("ALTER TABLE classes ADD COLUMN class_code VARCHAR(5)")
            
            # 创建索引
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_classes_class_code ON classes(class_code)")
            
            conn.commit()
            print("✅ 成功添加class_code字段和索引")
        else:
            print("✅ class_code字段已存在")
        
        # 检查数据
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        print(f"\n📊 当前班级数量: {class_count}")
        
        if class_count > 0:
            cursor.execute("SELECT id, class_name, grade, grade_level, class_code FROM classes LIMIT 5")
            classes = cursor.fetchall()
            
            print("\n📝 示例班级数据:")
            for cls in classes:
                print(f"  ID: {cls[0]}, 名称: {cls[1]}, 年级: {cls[2]}, 级别: {cls[3]}, 编码: {cls[4]}")
        
        conn.close()
        print("\n🎉 数据库检查和修复完成!")
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作失败: {e}")
        return False

if __name__ == "__main__":
    success = check_and_fix_database()
    if not success:
        sys.exit(1)