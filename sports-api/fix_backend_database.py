#!/usr/bin/env python3
"""
修复backend目录下的数据库文件
"""

import sqlite3
import os
from pathlib import Path

def fix_backend_database():
    """修复backend目录下的数据库"""
    # backend目录下的数据库路径
    db_path = "./sports_teaching.db"
    
    print(f"🔧 修复backend数据库: {db_path}")
    print(f"当前目录: {os.getcwd()}")
    print("=" * 50)
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查当前表结构
        print("1. 检查当前表结构...")
        cursor.execute("PRAGMA table_info(schools)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"   当前字段: {column_names}")
        
        # 2. 添加缺失的字段
        fields_to_add = [
            ('school_level', 'VARCHAR(50)', 'primary'),
            ('principal', 'VARCHAR(100)', ''),
            ('established_year', 'INTEGER', '1990'),
            ('email', 'VARCHAR(100)', ''),
            ('description', 'TEXT', ''),
            ('total_students', 'INTEGER', '0'),
            ('total_teachers', 'INTEGER', '0'),
            ('campus_area', 'VARCHAR(50)', ''),
            ('building_area', 'VARCHAR(50)', ''),
            ('school_image_url', 'VARCHAR(500)', 'NULL')
        ]
        
        print("\n2. 添加缺失字段...")
        for field_name, field_type, default_value in fields_to_add:
            if field_name not in column_names:
                try:
                    if default_value == 'NULL':
                        sql = f"ALTER TABLE schools ADD COLUMN {field_name} {field_type}"
                    else:
                        sql = f"ALTER TABLE schools ADD COLUMN {field_name} {field_type} DEFAULT '{default_value}'"
                    
                    cursor.execute(sql)
                    print(f"   ✅ 添加字段: {field_name}")
                except Exception as e:
                    print(f"   ❌ 添加字段 {field_name} 失败: {e}")
            else:
                print(f"   ℹ️  字段 {field_name} 已存在")
        
        # 3. 验证字段添加结果
        print("\n3. 验证字段添加结果...")
        cursor.execute("PRAGMA table_info(schools)")
        new_columns = cursor.fetchall()
        new_column_names = [col[1] for col in new_columns]
        
        print(f"   更新后字段数量: {len(new_column_names)}")
        
        # 检查关键字段
        has_school_level = 'school_level' in new_column_names
        print(f"   school_level字段存在: {'✅' if has_school_level else '❌'}")
        
        # 4. 更新现有记录的school_level字段
        if has_school_level:
            print("\n4. 更新现有记录...")
            cursor.execute("SELECT id, school_name FROM schools")
            schools = cursor.fetchall()
            
            for school_id, school_name in schools:
                # 设置默认的学校类型
                cursor.execute("UPDATE schools SET school_level = ? WHERE id = ?", ("primary", school_id))
                print(f"   ✅ 更新学校 {school_name} 的类型为 primary")
        
        conn.commit()
        
        # 5. 最终验证
        print("\n5. 最终验证...")
        cursor.execute("SELECT id, school_name, school_level FROM schools")
        schools = cursor.fetchall()
        
        for school_id, school_name, school_level in schools:
            print(f"   学校ID: {school_id}, 名称: {school_name}, 类型: {school_level}")
        
        conn.close()
        
        print("\n🎉 backend数据库修复完成！")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        return False

if __name__ == "__main__":
    success = fix_backend_database()
    if success:
        print("\n💡 现在可以重新测试FastAPI应用的学校类型保存功能")
    else:
        print("\n⚠️  修复失败，请检查错误信息")