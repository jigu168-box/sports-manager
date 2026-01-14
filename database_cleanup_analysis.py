#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库文件分析和清理方案
"""

import os
import sqlite3
from pathlib import Path

def analyze_database_files():
    """分析所有数据库文件"""
    
    print("🔍 分析数据库文件分布")
    print("=" * 60)
    
    # 查找所有.db文件
    db_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.db') and not file.startswith('test_'):
                full_path = os.path.join(root, file)
                db_files.append(full_path)
    
    # 按重要性分类
    main_databases = []
    backup_databases = []
    other_databases = []
    
    for db_file in db_files:
        if 'sports_teaching.db' in db_file and 'backup' not in db_file:
            main_databases.append(db_file)
        elif 'backup' in db_file or 'bak' in db_file:
            backup_databases.append(db_file)
        else:
            other_databases.append(db_file)
    
    print(f"📊 找到 {len(db_files)} 个数据库文件")
    print(f"   主数据库: {len(main_databases)} 个")
    print(f"   备份数据库: {len(backup_databases)} 个")
    print(f"   其他数据库: {len(other_databases)} 个")
    
    # 分析主数据库
    print(f"\n🎯 主数据库分析:")
    for db_file in main_databases:
        print(f"\n📄 {db_file}")
        try:
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            
            # 获取文件大小
            file_size = os.path.getsize(db_file) / 1024 / 1024  # MB
            
            # 获取数据统计
            cursor.execute("SELECT COUNT(*) FROM students")
            student_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM classes")
            class_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
            relation_count = cursor.fetchone()[0]
            
            # 获取最新数据时间
            cursor.execute("SELECT MAX(created_at) FROM students")
            latest_student = cursor.fetchone()[0]
            
            print(f"   📊 大小: {file_size:.2f} MB")
            print(f"   📊 数据: {student_count} 学生, {class_count} 班级, {relation_count} 关联")
            print(f"   📊 最新学生: {latest_student}")
            
            conn.close()
            
        except Exception as e:
            print(f"   ❌ 读取失败: {str(e)}")
    
    # 分析备份数据库
    print(f"\n💾 备份数据库:")
    for db_file in backup_databases[:5]:  # 只显示前5个
        print(f"   📄 {db_file}")
        try:
            file_size = os.path.getsize(db_file) / 1024 / 1024  # MB
            print(f"      大小: {file_size:.2f} MB")
        except:
            print(f"      无法读取")
    
    if len(backup_databases) > 5:
        print(f"   ... 还有 {len(backup_databases) - 5} 个备份文件")
    
    return main_databases, backup_databases, other_databases

def recommend_cleanup_plan(main_databases, backup_databases, other_databases):
    """推荐清理方案"""
    
    print(f"\n🎯 数据库清理建议")
    print("=" * 60)
    
    # 确定主数据库
    if len(main_databases) > 1:
        print("⚠️  发现多个主数据库文件，这是问题的根源！")
        print("📋 建议保留的主数据库:")
        
        # 分析哪个数据库数据最新最完整
        best_db = None
        best_score = 0
        
        for db_file in main_databases:
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                
                cursor.execute("SELECT COUNT(*) FROM students")
                student_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
                relation_count = cursor.fetchone()[0]
                
                # 计算分数：学生数 + 关联数
                score = student_count + relation_count
                
                print(f"   📄 {db_file}: {student_count} 学生, {relation_count} 关联 (分数: {score})")
                
                if score > best_score:
                    best_score = score
                    best_db = db_file
                
                conn.close()
                
            except Exception as e:
                print(f"   ❌ {db_file}: 读取失败")
        
        if best_db:
            print(f"\n✅ 推荐保留: {best_db} (数据最完整)")
            print(f"❌ 建议删除其他主数据库文件")
    
    # 备份文件清理建议
    if backup_databases:
        print(f"\n💾 备份文件清理建议:")
        print(f"   📊 共 {len(backup_databases)} 个备份文件")
        print(f"   💡 建议保留最近的 3-5 个备份，删除其余的")
        
        # 按修改时间排序
        backup_with_time = []
        for db_file in backup_databases:
            try:
                mtime = os.path.getmtime(db_file)
                backup_with_time.append((db_file, mtime))
            except:
                pass
        
        backup_with_time.sort(key=lambda x: x[1], reverse=True)
        
        print(f"   ✅ 建议保留最新的5个:")
        for i, (db_file, mtime) in enumerate(backup_with_time[:5]):
            print(f"      {i+1}. {db_file}")
        
        if len(backup_with_time) > 5:
            print(f"   ❌ 建议删除其余 {len(backup_with_time) - 5} 个旧备份")
    
    return best_db if len(main_databases) > 1 else main_databases[0] if main_databases else None

if __name__ == "__main__":
    main_dbs, backup_dbs, other_dbs = analyze_database_files()
    best_db = recommend_cleanup_plan(main_dbs, backup_dbs, other_dbs)
    
    print(f"\n🎯 总结:")
    print(f"   主要问题: 存在 {len(main_dbs)} 个主数据库文件")
    print(f"   推荐保留: {best_db}")
    print(f"   需要清理: {len(backup_dbs)} 个备份文件")