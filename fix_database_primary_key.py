#!/usr/bin/env python3
"""
修复数据库主键问题
确保classes表的id字段正确设置为自增主键
"""

import sqlite3
import os

def check_table_schema():
    """检查表结构"""
    print("🔍 检查classes表结构...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 获取表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("📋 当前表结构:")
        id_column_info = None
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            print(f"   {name:20s} | {type_:15s} | PK: {pk} | NOT NULL: {notnull}")
            if name == 'id':
                id_column_info = column
        
        if id_column_info:
            _, name, type_, notnull, default_value, pk = id_column_info
            if pk == 1 and 'INTEGER' in type_.upper():
                print("✅ id字段配置正确")
                return True
            else:
                print(f"❌ id字段配置有问题: type={type_}, pk={pk}")
                return False
        else:
            print("❌ 找不到id字段")
            return False
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查表结构失败: {e}")
        return False

def recreate_classes_table():
    """重新创建classes表"""
    print("\n🔧 重新创建classes表...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 1. 检查是否有数据需要备份
        cursor.execute("SELECT COUNT(*) FROM classes")
        count = cursor.fetchone()[0]
        print(f"📊 当前数据条数: {count}")
        
        backup_data = []
        if count > 0:
            print("📋 备份现有数据...")
            cursor.execute("""
                SELECT class_name, class_code, grade, grade_code, academic_year,
                       class_teacher_id, class_teacher_name, assistant_teacher_name,
                       classroom, max_student_count, current_student_count,
                       school_id, status, start_date, end_date, created_at, updated_at
                FROM classes
            """)
            backup_data = cursor.fetchall()
            print(f"✅ 备份了 {len(backup_data)} 条数据")
        
        # 2. 删除原表
        print("🗑️ 删除原表...")
        cursor.execute("DROP TABLE IF EXISTS classes")
        
        # 3. 创建新表（确保id字段正确）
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
        
        # 4. 恢复数据
        if backup_data:
            print("📥 恢复数据...")
            cursor.executemany("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    class_teacher_id, class_teacher_name, assistant_teacher_name,
                    classroom, max_student_count, current_student_count,
                    school_id, status, start_date, end_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, backup_data)
            print(f"✅ 恢复了 {len(backup_data)} 条数据")
        
        # 5. 验证新表
        print("✅ 验证新表...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            if name == 'id':
                print(f"   ID字段: {type_}, PRIMARY KEY: {pk == 1}")
                break
        
        # 6. 测试插入
        print("🧪 测试插入...")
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
        print(f"✅ 测试插入成功，自动生成ID: {test_id}")
        
        # 清理测试数据
        cursor.execute("DELETE FROM classes WHERE id = ?", (test_id,))
        
        conn.commit()
        conn.close()
        
        print("✅ 表重建完成!")
        return True
        
    except Exception as e:
        print(f"❌ 重建表失败: {e}")
        return False

def test_database_operations():
    """测试数据库操作"""
    print("\n🧪 测试数据库操作...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 测试插入
        cursor.execute("""
            INSERT INTO classes (
                class_name, class_code, grade, grade_code, academic_year,
                classroom, max_student_count, status, start_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            '最终测试班级', '88888', '最终测试年级', '88', '2025-2026',
            '最终测试教室', 45, 'active', '2025-01-10'
        ))
        
        conn.commit()
        test_id = cursor.lastrowid
        print(f"✅ 插入成功，ID: {test_id}")
        
        # 测试查询
        cursor.execute("""
            SELECT id, class_name, classroom, max_student_count 
            FROM classes WHERE id = ?
        """, (test_id,))
        
        result = cursor.fetchone()
        if result:
            print(f"✅ 查询成功: ID={result[0]}, 班级={result[1]}, 教室={result[2]}, 最大人数={result[3]}")
        else:
            print("❌ 查询失败")
            return False
        
        # 测试更新
        cursor.execute("""
            UPDATE classes SET classroom = ?, max_student_count = ?
            WHERE id = ?
        """, ('更新后教室', 55, test_id))
        
        conn.commit()
        
        # 验证更新
        cursor.execute("""
            SELECT classroom, max_student_count FROM classes WHERE id = ?
        """, (test_id,))
        
        updated_result = cursor.fetchone()
        if updated_result and updated_result[0] == '更新后教室' and updated_result[1] == 55:
            print("✅ 更新成功")
        else:
            print("❌ 更新失败")
            return False
        
        # 清理
        cursor.execute("DELETE FROM classes WHERE id = ?", (test_id,))
        conn.commit()
        print("🧹 测试数据已清理")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 修复数据库主键问题")
    print("=" * 40)
    
    try:
        # 1. 检查表结构
        if check_table_schema():
            print("✅ 表结构检查通过")
        else:
            print("⚠️ 表结构有问题，需要重建")
            
            # 2. 重建表
            if not recreate_classes_table():
                print("❌ 表重建失败")
                exit(1)
        
        # 3. 测试数据库操作
        if test_database_operations():
            print("\n✅ 数据库修复完成!")
            print("🎯 现在可以正常进行数据库操作了")
        else:
            print("\n❌ 数据库操作仍有问题")
            exit(1)
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        exit(1)