#!/usr/bin/env python3
"""
调试数据库结构和学校信息保存问题
"""

import sqlite3
import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def check_database_schema():
    """检查数据库结构"""
    db_path = "sports_teaching.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return
    
    print("🔍 检查数据库结构")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查schools表结构
        print("1. Schools表结构:")
        cursor.execute("PRAGMA table_info(schools)")
        columns = cursor.fetchall()
        
        for col in columns:
            col_id, name, type_info, not_null, default, pk = col
            print(f"   {name}: {type_info} (默认值: {default})")
        
        # 2. 检查是否有school_level字段
        has_school_level = any(col[1] == 'school_level' for col in columns)
        print(f"\n2. school_level字段存在: {'✅ 是' if has_school_level else '❌ 否'}")
        
        # 3. 查看当前学校数据
        print("\n3. 当前学校数据:")
        if has_school_level:
            cursor.execute("SELECT id, school_name, school_level, principal FROM schools")
        else:
            cursor.execute("SELECT id, school_name, address FROM schools")
        
        schools = cursor.fetchall()
        if schools:
            for school in schools:
                print(f"   学校ID: {school[0]}")
                print(f"   学校名称: {school[1]}")
                if has_school_level:
                    print(f"   学校类型: {school[2]}")
                    print(f"   校长: {school[3]}")
                else:
                    print(f"   地址: {school[2]}")
                print()
        else:
            print("   没有学校数据")
        
        # 4. 测试更新school_level
        if has_school_level and schools:
            print("4. 测试更新school_level字段:")
            school_id = schools[0][0]
            
            # 更新为middle
            cursor.execute("UPDATE schools SET school_level = ? WHERE id = ?", ("middle", school_id))
            conn.commit()
            print("   ✅ 更新school_level为'middle'")
            
            # 验证更新结果
            cursor.execute("SELECT school_level FROM schools WHERE id = ?", (school_id,))
            result = cursor.fetchone()
            if result and result[0] == "middle":
                print("   ✅ 验证成功：school_level已更新为'middle'")
            else:
                print(f"   ❌ 验证失败：school_level为'{result[0] if result else None}'")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库操作失败: {e}")

def check_model_definition():
    """检查模型定义"""
    print("\n🔍 检查模型定义")
    print("=" * 50)
    
    try:
        from models import School
        from sqlalchemy import inspect
        
        # 获取模型的列信息
        mapper = inspect(School)
        columns = [column.key for column in mapper.columns]
        
        print("School模型定义的字段:")
        for col in columns:
            print(f"   - {col}")
        
        has_school_level_in_model = 'school_level' in columns
        print(f"\nschool_level字段在模型中: {'✅ 是' if has_school_level_in_model else '❌ 否'}")
        
        if not has_school_level_in_model:
            print("\n⚠️  问题发现：模型中缺少school_level字段定义！")
            print("   需要在models.py中的School类添加school_level字段")
        
    except Exception as e:
        print(f"❌ 检查模型失败: {e}")

if __name__ == "__main__":
    check_database_schema()
    check_model_definition()