#!/usr/bin/env python3
"""
修复数据库中缺失的sports_teacher_name字段
"""

import sqlite3
import os
import sys

def check_and_add_sports_teacher_field():
    """检查并添加sports_teacher_name字段到classes表"""
    
    db_path = "sports_teaching.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 检查classes表结构...")
        
        # 获取classes表的列信息
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("📋 当前classes表字段:")
        column_names = []
        for col in columns:
            column_names.append(col[1])
            print(f"  - {col[1]} ({col[2]})")
        
        # 检查是否已有sports_teacher_name字段
        if 'sports_teacher_name' in column_names:
            print("✅ sports_teacher_name字段已存在")
            return True
        
        print("⚠️  sports_teacher_name字段不存在，正在添加...")
        
        # 添加sports_teacher_name字段
        cursor.execute("""
            ALTER TABLE classes 
            ADD COLUMN sports_teacher_name TEXT
        """)
        
        print("✅ 成功添加sports_teacher_name字段")
        
        # 验证字段是否添加成功
        cursor.execute("PRAGMA table_info(classes)")
        columns_after = cursor.fetchall()
        
        print("📋 更新后的classes表字段:")
        for col in columns_after:
            print(f"  - {col[1]} ({col[2]})")
        
        # 提交更改
        conn.commit()
        
        print("💾 数据库更改已保存")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ 数据库操作失败: {e}")
        return False
    
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False
    
    finally:
        if conn:
            conn.close()

def test_field_access():
    """测试字段访问是否正常"""
    
    db_path = "sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🧪 测试sports_teacher_name字段访问...")
        
        # 测试查询
        cursor.execute("""
            SELECT id, class_name, sports_teacher_name 
            FROM classes 
            LIMIT 3
        """)
        
        results = cursor.fetchall()
        
        print("✅ 字段访问测试成功")
        print("📊 测试数据:")
        for row in results:
            print(f"  ID: {row[0]}, 班级: {row[1]}, 体育教师: {row[2] or '未设置'}")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ 字段访问测试失败: {e}")
        return False
    
    finally:
        if conn:
            conn.close()

def update_sample_data():
    """更新一些示例数据"""
    
    db_path = "sports_teaching.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📝 更新示例体育教师数据...")
        
        # 获取前几个班级
        cursor.execute("SELECT id, class_name FROM classes LIMIT 5")
        classes = cursor.fetchall()
        
        sample_teachers = [
            "张老师", "李老师", "王老师", "刘老师", "陈老师"
        ]
        
        for i, (class_id, class_name) in enumerate(classes):
            teacher_name = sample_teachers[i % len(sample_teachers)]
            
            cursor.execute("""
                UPDATE classes 
                SET sports_teacher_name = ? 
                WHERE id = ?
            """, (teacher_name, class_id))
            
            print(f"  ✅ {class_name} -> 体育教师: {teacher_name}")
        
        conn.commit()
        print("💾 示例数据更新完成")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ 示例数据更新失败: {e}")
        return False
    
    finally:
        if conn:
            conn.close()

def main():
    """主函数"""
    
    print("=" * 60)
    print("🔧 修复sports_teacher_name字段")
    print("=" * 60)
    
    # 步骤1: 检查并添加字段
    if not check_and_add_sports_teacher_field():
        print("❌ 字段添加失败")
        sys.exit(1)
    
    # 步骤2: 测试字段访问
    if not test_field_access():
        print("❌ 字段访问测试失败")
        sys.exit(1)
    
    # 步骤3: 更新示例数据
    if not update_sample_data():
        print("⚠️  示例数据更新失败，但字段已添加成功")
    
    print("=" * 60)
    print("✅ sports_teacher_name字段修复完成!")
    print("💡 建议:")
    print("   1. 重启后端服务以刷新SQLAlchemy模型缓存")
    print("   2. 测试班级管理功能")
    print("   3. 检查体育教师字段是否正常显示和编辑")
    print("=" * 60)

if __name__ == "__main__":
    main()