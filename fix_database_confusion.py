#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复数据库混乱问题 - 统一数据库文件
"""

import os
import shutil
import sqlite3
from pathlib import Path

def backup_databases():
    """备份所有数据库文件"""
    print("💾 备份现有数据库文件...")
    
    db_files = [
        "sports_teaching.db",
        "backend/sports_teaching.db", 
        "backend - 副本/sports_teaching.db"
    ]
    
    backup_dir = "database_backup"
    os.makedirs(backup_dir, exist_ok=True)
    
    for db_file in db_files:
        if os.path.exists(db_file):
            backup_name = db_file.replace("/", "_").replace("\\", "_").replace(" - ", "_")
            backup_path = os.path.join(backup_dir, f"{backup_name}.backup")
            shutil.copy2(db_file, backup_path)
            print(f"✅ 备份: {db_file} -> {backup_path}")

def reset_all_databases():
    """重置所有数据库文件"""
    print("\n🔄 重置所有数据库文件...")
    
    db_files = [
        "sports_teaching.db",
        "backend/sports_teaching.db"
    ]
    
    for db_file in db_files:
        if os.path.exists(db_file):
            print(f"\n📊 重置数据库: {db_file}")
            reset_single_database(db_file)

def reset_single_database(db_path):
    """重置单个数据库"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 删除所有学生-班级关系
        cursor.execute("DELETE FROM student_class_relations")
        relations_deleted = cursor.rowcount
        print(f"  ✅ 删除学生-班级关系: {relations_deleted} 条")
        
        # 2. 删除所有学生数据
        cursor.execute("DELETE FROM students")
        students_deleted = cursor.rowcount
        print(f"  ✅ 删除学生数据: {students_deleted} 条")
        
        # 3. 删除所有班级数据
        cursor.execute("DELETE FROM classes")
        classes_deleted = cursor.rowcount
        print(f"  ✅ 删除班级数据: {classes_deleted} 条")
        
        # 4. 重置自增ID
        cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')")
        print(f"  ✅ 重置自增ID序列")
        
        # 5. 清理备份表（如果存在）
        try:
            cursor.execute("DROP TABLE IF EXISTS student_class_relations_backup")
            print(f"  ✅ 删除备份表")
        except:
            pass
        
        # 提交更改
        conn.commit()
        
        # 验证清理结果
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count = cursor.fetchone()[0]
        
        print(f"  📊 清理后: 学生{student_count}, 班级{class_count}, 关系{relation_count}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"  ❌ 重置失败: {str(e)}")
        return False

def unify_database_config():
    """统一数据库配置"""
    print("\n🔧 统一数据库配置...")
    
    # 确保根目录有主数据库文件
    main_db = "sports_teaching.db"
    backend_db = "backend/sports_teaching.db"
    
    if os.path.exists(backend_db) and not os.path.exists(main_db):
        print(f"📋 复制 {backend_db} 到 {main_db}")
        shutil.copy2(backend_db, main_db)
    
    # 删除多余的数据库文件
    extra_files = [
        "backend/sports_teaching.db",
        "backend - 副本/sports_teaching.db"
    ]
    
    for extra_file in extra_files:
        if os.path.exists(extra_file):
            print(f"🗑️  删除多余文件: {extra_file}")
            os.remove(extra_file)

def verify_final_state():
    """验证最终状态"""
    print("\n✅ 验证最终状态...")
    
    main_db = "sports_teaching.db"
    
    if not os.path.exists(main_db):
        print("❌ 主数据库文件不存在")
        return False
    
    try:
        conn = sqlite3.connect(main_db)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count = cursor.fetchone()[0]
        
        print(f"📊 最终状态:")
        print(f"   学生数量: {student_count}")
        print(f"   班级数量: {class_count}")
        print(f"   关系数量: {relation_count}")
        
        conn.close()
        
        if student_count == 0 and class_count == 0 and relation_count == 0:
            print("✅ 数据库已完全清空，可以重新导入")
            return True
        else:
            print("⚠️  数据库可能没有完全清理")
            return False
            
    except Exception as e:
        print(f"❌ 验证失败: {str(e)}")
        return False

def main():
    print("🔧 数据库混乱修复工具")
    print("=" * 60)
    
    print("⚠️  警告：此操作将：")
    print("   1. 备份所有现有数据库文件")
    print("   2. 重置所有数据库中的学生和班级数据")
    print("   3. 统一为单一数据库文件")
    print("   4. 删除多余的数据库文件")
    
    confirm = input("\n确认执行吗？请输入 'FIX' 确认: ").strip()
    
    if confirm != 'FIX':
        print("❌ 操作已取消")
        return
    
    # 1. 备份数据库
    backup_databases()
    
    # 2. 重置所有数据库
    reset_all_databases()
    
    # 3. 统一数据库配置
    unify_database_config()
    
    # 4. 验证最终状态
    if verify_final_state():
        print("\n🎉 数据库混乱修复完成！")
        print("💡 现在系统使用统一的数据库文件: sports_teaching.db")
        print("💡 V1和V2 API都将连接到同一个数据库")
        print("💡 可以安全地重新导入学生数据")
    else:
        print("\n❌ 修复可能不完整，请检查")

if __name__ == "__main__":
    main()