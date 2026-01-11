#!/usr/bin/env python3
"""
修复后端数据库的classroom字段
"""

import sqlite3
import os
from datetime import datetime

def fix_backend_database():
    """修复后端数据库"""
    print("🚀 修复后端数据库...")
    
    db_path = "backend/sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 检查当前表结构
        print("🔍 检查当前表结构...")
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        has_classroom = False
        column_names = []
        
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            column_names.append(name)
            if name == 'classroom':
                has_classroom = True
        
        print(f"   classroom字段存在: {has_classroom}")
        print(f"   当前字段: {', '.join(column_names)}")
        
        if has_classroom:
            print("✅ classroom字段已存在，无需修复")
            conn.close()
            return True
        
        # 2. 备份现有数据
        print("📋 备份现有数据...")
        cursor.execute("SELECT COUNT(*) FROM classes")
        count = cursor.fetchone()[0]
        print(f"   当前数据条数: {count}")
        
        backup_data = []
        if count > 0:
            # 获取所有现有字段的数据
            field_list = ', '.join(column_names)
            cursor.execute(f"SELECT {field_list} FROM classes")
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
        
        # 4. 恢复数据（添加classroom字段）
        if backup_data:
            print("📥 恢复数据...")
            
            # 构建插入语句，为classroom字段添加默认值
            insert_fields = []
            value_placeholders = []
            
            for col_name in column_names:
                if col_name != 'grade_level':  # 跳过grade_level字段
                    insert_fields.append(col_name)
                    value_placeholders.append('?')
            
            # 添加classroom字段
            insert_fields.append('classroom')
            value_placeholders.append('?')
            
            insert_sql = f"""
                INSERT INTO classes ({', '.join(insert_fields)})
                VALUES ({', '.join(value_placeholders)})
            """
            
            # 准备数据，为每行添加classroom默认值
            restored_data = []
            for row in backup_data:
                # 过滤掉grade_level字段（如果存在）
                filtered_row = []
                for i, col_name in enumerate(column_names):
                    if col_name != 'grade_level':
                        filtered_row.append(row[i])
                
                # 添加classroom默认值
                filtered_row.append('')  # 空字符串作为默认值
                restored_data.append(tuple(filtered_row))
            
            cursor.executemany(insert_sql, restored_data)
            print(f"   恢复了 {len(restored_data)} 条数据")
        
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
        
        print("✅ 后端数据库修复完成!")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        return False

if __name__ == "__main__":
    if fix_backend_database():
        print("\n🎯 修复成功!")
        print("现在重启后端服务应该可以正常工作了")
    else:
        print("\n❌ 修复失败!")
        exit(1)