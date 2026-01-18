#!/usr/bin/env python3
"""
创建系统设置表并初始化当前学年
"""

import sqlite3
from datetime import datetime
import os

def create_system_settings_table():
    """创建系统设置表"""
    print("🔧 创建系统设置表...")
    
    # 连接数据库
    db_path = "sports_teaching.db"
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否已存在
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='system_settings'
        """)
        
        if cursor.fetchone():
            print("✅ 系统设置表已存在")
        else:
            # 创建系统设置表
            cursor.execute("""
                CREATE TABLE system_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key VARCHAR(100) UNIQUE NOT NULL,
                    setting_value TEXT,
                    setting_type VARCHAR(20) DEFAULT 'string',
                    description VARCHAR(500),
                    category VARCHAR(50) DEFAULT 'general',
                    is_system BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("✅ 系统设置表创建成功")
        
        # 初始化当前学年设置
        cursor.execute("""
            SELECT setting_value FROM system_settings 
            WHERE setting_key = 'current_academic_year'
        """)
        
        existing_year = cursor.fetchone()
        
        if not existing_year:
            # 自动生成当前学年
            current_year = datetime.now().year
            current_month = datetime.now().month
            
            if current_month >= 9:  # 9月开始新学年
                academic_year = f"{current_year}-{current_year + 1}"
            else:
                academic_year = f"{current_year - 1}-{current_year}"
            
            cursor.execute("""
                INSERT INTO system_settings 
                (setting_key, setting_value, setting_type, description, category, is_system)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                'current_academic_year',
                academic_year,
                'string',
                '当前学年',
                'academic',
                1
            ))
            
            print(f"✅ 初始化当前学年: {academic_year}")
        else:
            print(f"✅ 当前学年已设置: {existing_year[0]}")
        
        # 添加其他系统设置
        default_settings = [
            {
                'key': 'system_name',
                'value': '体育教学辅助系统',
                'type': 'string',
                'description': '系统名称',
                'category': 'general'
            },
            {
                'key': 'system_version',
                'value': '2.0.0',
                'type': 'string',
                'description': '系统版本',
                'category': 'general'
            },
            {
                'key': 'max_students_per_class',
                'value': '50',
                'type': 'int',
                'description': '每班最大学生数',
                'category': 'academic'
            },
            {
                'key': 'enable_auto_class_code',
                'value': 'true',
                'type': 'bool',
                'description': '启用自动班级编码',
                'category': 'academic'
            }
        ]
        
        for setting in default_settings:
            cursor.execute("""
                SELECT id FROM system_settings WHERE setting_key = ?
            """, (setting['key'],))
            
            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO system_settings 
                    (setting_key, setting_value, setting_type, description, category, is_system)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    setting['key'],
                    setting['value'],
                    setting['type'],
                    setting['description'],
                    setting['category'],
                    0
                ))
                print(f"✅ 添加设置: {setting['key']} = {setting['value']}")
        
        conn.commit()
        
        # 显示所有系统设置
        print("\n📋 当前系统设置:")
        cursor.execute("""
            SELECT setting_key, setting_value, description, category 
            FROM system_settings 
            ORDER BY category, setting_key
        """)
        
        settings = cursor.fetchall()
        current_category = None
        
        for setting in settings:
            key, value, description, category = setting
            
            if category != current_category:
                print(f"\n📁 {category.upper()}:")
                current_category = category
            
            print(f"   {key}: {value} ({description})")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 创建系统设置表失败: {e}")
        return False

def update_classes_with_academic_year():
    """更新现有班级的学年字段"""
    print("\n🔧 更新现有班级的学年字段...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 获取当前学年
        cursor.execute("""
            SELECT setting_value FROM system_settings 
            WHERE setting_key = 'current_academic_year'
        """)
        
        result = cursor.fetchone()
        if not result:
            print("❌ 未找到当前学年设置")
            return False
        
        current_academic_year = result[0]
        
        # 检查班级表中是否有academic_year字段
        cursor.execute("PRAGMA table_info(classes)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'academic_year' not in columns:
            print("⚠️ 班级表中没有academic_year字段，跳过更新")
            return True
        
        # 更新没有学年的班级
        cursor.execute("""
            UPDATE classes 
            SET academic_year = ? 
            WHERE academic_year IS NULL OR academic_year = ''
        """, (current_academic_year,))
        
        updated_count = cursor.rowcount
        
        if updated_count > 0:
            print(f"✅ 更新了 {updated_count} 个班级的学年为: {current_academic_year}")
        else:
            print("✅ 所有班级都已有学年设置")
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 更新班级学年失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 系统设置表初始化")
    print("=" * 50)
    
    try:
        # 创建系统设置表
        if create_system_settings_table():
            # 更新现有班级
            update_classes_with_academic_year()
            
            print("\n" + "=" * 50)
            print("✅ 系统设置表初始化完成!")
            
            print("\n📝 完成的操作:")
            print("1. ✅ 创建system_settings表")
            print("2. ✅ 初始化当前学年设置")
            print("3. ✅ 添加默认系统设置")
            print("4. ✅ 更新现有班级学年")
            
            print("\n🎯 后续操作:")
            print("1. 重启后端服务以加载新的API")
            print("2. 在前端使用学年管理功能")
            print("3. 测试班级创建的学年同步")
        else:
            print("❌ 系统设置表初始化失败")
            exit(1)
            
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        exit(1)