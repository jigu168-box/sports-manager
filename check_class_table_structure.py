#!/usr/bin/env python3
"""
检查班级表结构，确认classroom字段是否存在
"""

import sqlite3
import os

def check_class_table_structure():
    """检查班级表结构"""
    print("🔍 检查班级表结构...")
    
    db_path = "sports_teaching.db"
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取classes表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("📋 classes表字段结构:")
        classroom_exists = False
        max_student_count_exists = False
        
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            print(f"   {name:20s} | {type_:15s} | {'NOT NULL' if notnull else 'NULL':8s} | {default_value or 'None':10s}")
            
            if name == 'classroom':
                classroom_exists = True
            if name == 'max_student_count':
                max_student_count_exists = True
        
        print(f"\n📊 字段检查结果:")
        print(f"   classroom字段: {'✅ 存在' if classroom_exists else '❌ 不存在'}")
        print(f"   max_student_count字段: {'✅ 存在' if max_student_count_exists else '❌ 不存在'}")
        
        # 如果字段不存在，提供添加建议
        if not classroom_exists or not max_student_count_exists:
            print(f"\n🔧 需要添加的字段:")
            if not classroom_exists:
                print("   ALTER TABLE classes ADD COLUMN classroom VARCHAR(100);")
            if not max_student_count_exists:
                print("   ALTER TABLE classes ADD COLUMN max_student_count INTEGER DEFAULT 50;")
        
        conn.close()
        return classroom_exists and max_student_count_exists
        
    except Exception as e:
        print(f"❌ 检查表结构失败: {e}")
        return False

def add_missing_fields():
    """添加缺失的字段"""
    print("\n🔧 添加缺失的字段...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 检查并添加classroom字段
        cursor.execute("PRAGMA table_info(classes)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'classroom' not in columns:
            cursor.execute("ALTER TABLE classes ADD COLUMN classroom VARCHAR(100)")
            print("✅ 添加classroom字段成功")
        else:
            print("✅ classroom字段已存在")
        
        if 'max_student_count' not in columns:
            cursor.execute("ALTER TABLE classes ADD COLUMN max_student_count INTEGER DEFAULT 50")
            print("✅ 添加max_student_count字段成功")
        else:
            print("✅ max_student_count字段已存在")
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 添加字段失败: {e}")
        return False

def update_model_file():
    """更新模型文件建议"""
    print("\n📝 模型文件更新建议:")
    
    model_update = '''
# 在Class模型中添加以下字段（在assistant_teacher_name后面）:

    # 班级设施信息
    classroom = Column(String(100), comment="教室位置")
    
    # 注意：max_student_count字段已存在，无需添加
'''
    
    print(model_update)

if __name__ == "__main__":
    print("🚀 班级表结构检查")
    print("=" * 50)
    
    try:
        # 检查表结构
        fields_complete = check_class_table_structure()
        
        if not fields_complete:
            # 添加缺失字段
            if add_missing_fields():
                print("\n✅ 字段添加完成，重新检查...")
                check_class_table_structure()
        
        # 提供模型更新建议
        update_model_file()
        
        print("\n" + "=" * 50)
        print("✅ 班级表结构检查完成!")
        
        print("\n📝 后续操作:")
        print("1. 更新backend/models.py中的Class模型")
        print("2. 重启后端服务")
        print("3. 测试班级编辑功能")
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        exit(1)