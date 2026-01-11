#!/usr/bin/env python3
"""
简单的数据库修复脚本
修复classes表的主键和classroom字段问题
"""

import sqlite3
import os
from datetime import datetime

def fix_database():
    """修复数据库"""
    print("🚀 开始修复数据库...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 1. 检查当前表结构
        print("🔍 检查当前表结构...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        has_classroom = False
        has_proper_id = False
        
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            if name == 'classroom':
                has_classroom = True
            if name == 'id' and pk == 1:
                has_proper_id = True
        
        print(f"   classroom字段存在: {has_classroom}")
        print(f"   id字段为主键: {has_proper_id}")
        
        # 2. 备份现有数据
        print("📋 备份现有数据...")
        cursor.execute("SELECT COUNT(*) FROM classes")
        count = cursor.fetchone()[0]
        print(f"   当前数据条数: {count}")
        
        backup_data = []
        if count > 0:
            cursor.execute("""
                SELECT class_name, class_code, grade, grade_code, academic_year,
                       class_teacher_id, class_teacher_name, assistant_teacher_name,
                       COALESCE(classroom, '') as classroom,
                       max_student_count, current_student_count,
                       school_id, status, start_date, end_date, created_at, updated_at
                FROM classes
            """)
            backup_data = cursor.fetchall()
            print(f"   备份了 {len(backup_data)} 条数据")
        
        # 3. 删除并重建表
        print("🔧 重建表结构...")
        cursor.execute("DROP TABLE IF EXISTS classes")
        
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
        
        # 4. 恢复数据（去重处理）
        if backup_data:
            print("📥 恢复数据...")
            seen_codes = set()
            unique_data = []
            
            for row in backup_data:
                class_code = row[1]
                if class_code not in seen_codes:
                    seen_codes.add(class_code)
                    unique_data.append(row)
                else:
                    print(f"   跳过重复的班级编码: {class_code}")
            
            cursor.executemany("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_id, class_teacher_name, assistant_teacher_name,
                    classroom, max_student_count, current_student_count,
                    school_id, status, start_date, end_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, unique_data)
            
            print(f"   恢复了 {len(unique_data)} 条唯一数据")
        
        # 5. 验证修复结果
        print("✅ 验证修复结果...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            if name == 'id':
                print(f"   ID字段: {type_}, PRIMARY KEY: {pk == 1}")
            elif name == 'classroom':
                print(f"   classroom字段: {type_}")
        
        # 6. 测试插入和更新
        print("🧪 测试数据库操作...")
        
        # 插入测试
        cursor.execute("""
            INSERT INTO classes (
                class_name, class_code, grade, grade_code, academic_year,
                classroom, max_student_count, status, start_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            '测试班级', '99999', '测试年级', '99', '2025-2026',
            '测试教室', 50, 'active', '2025-01-10'
        ))
        
        test_id = cursor.lastrowid
        print(f"   插入测试成功，ID: {test_id}")
        
        # 更新测试
        cursor.execute("""
            UPDATE classes SET classroom = ?, max_student_count = ?
            WHERE id = ?
        """, ('更新教室', 55, test_id))
        
        # 查询验证
        cursor.execute("""
            SELECT classroom, max_student_count FROM classes WHERE id = ?
        """, (test_id,))
        
        result = cursor.fetchone()
        if result and result[0] == '更新教室' and result[1] == 55:
            print("   更新测试成功")
        else:
            print("   更新测试失败")
            return False
        
        # 清理测试数据
        cursor.execute("DELETE FROM classes WHERE id = ?", (test_id,))
        
        conn.commit()
        conn.close()
        
        print("✅ 数据库修复完成!")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        return False

if __name__ == "__main__":
    if fix_database():
        print("\n🎯 修复成功!")
        print("现在可以正常使用班级编辑功能了")
        print("建议重启后端服务以清除SQLAlchemy缓存")
    else:
        print("\n❌ 修复失败!")
        exit(1)