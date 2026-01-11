#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库重置脚本 - 为重新导入准备干净的数据库
"""

import os
import sys
import sqlite3
from pathlib import Path

def reset_database():
    """重置数据库，清空所有学生和班级数据"""
    
    # 数据库文件路径
    db_path = "sports_teaching.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 开始重置数据库...")
        
        # 1. 删除所有学生-班级关系
        cursor.execute("DELETE FROM student_class_relations")
        relations_deleted = cursor.rowcount
        print(f"✅ 删除学生-班级关系: {relations_deleted} 条")
        
        # 2. 删除所有学生数据
        cursor.execute("DELETE FROM students")
        students_deleted = cursor.rowcount
        print(f"✅ 删除学生数据: {students_deleted} 条")
        
        # 3. 删除所有班级数据
        cursor.execute("DELETE FROM classes")
        classes_deleted = cursor.rowcount
        print(f"✅ 删除班级数据: {classes_deleted} 条")
        
        # 4. 重置自增ID
        cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')")
        print("✅ 重置自增ID序列")
        
        # 5. 清理可能的体测数据（如果存在）
        try:
            cursor.execute("DELETE FROM fitness_tests")
            fitness_deleted = cursor.rowcount
            print(f"✅ 删除体测数据: {fitness_deleted} 条")
        except sqlite3.OperationalError:
            print("ℹ️  体测表不存在，跳过")
        
        # 6. 清理可能的成绩数据（如果存在）
        try:
            cursor.execute("DELETE FROM scores")
            scores_deleted = cursor.rowcount
            print(f"✅ 删除成绩数据: {scores_deleted} 条")
        except sqlite3.OperationalError:
            print("ℹ️  成绩表不存在，跳过")
        
        # 提交更改
        conn.commit()
        
        # 验证清理结果
        cursor.execute("SELECT COUNT(*) FROM students")
        student_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM classes")
        class_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        relation_count = cursor.fetchone()[0]
        
        print(f"\n📊 清理后统计:")
        print(f"   学生数量: {student_count}")
        print(f"   班级数量: {class_count}")
        print(f"   关系数量: {relation_count}")
        
        if student_count == 0 and class_count == 0 and relation_count == 0:
            print("\n✅ 数据库重置成功！现在可以重新导入数据了。")
            return True
        else:
            print("\n⚠️  数据库可能没有完全清理干净")
            return False
            
    except Exception as e:
        print(f"❌ 重置数据库时出错: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def backup_database():
    """备份当前数据库"""
    db_path = "sports_teaching.db"
    backup_path = f"sports_teaching_backup_{int(time.time())}.db"
    
    try:
        import shutil
        import time
        shutil.copy2(db_path, backup_path)
        print(f"✅ 数据库已备份到: {backup_path}")
        return True
    except Exception as e:
        print(f"❌ 备份失败: {str(e)}")
        return False

def main():
    print("🗄️  数据库重置工具")
    print("=" * 50)
    
    # 询问是否备份
    backup_choice = input("是否要先备份当前数据库？(y/N): ").lower().strip()
    if backup_choice in ['y', 'yes']:
        if not backup_database():
            print("备份失败，是否继续？(y/N): ", end="")
            if input().lower().strip() not in ['y', 'yes']:
                return
    
    # 确认重置
    print("\n⚠️  警告：此操作将永久删除所有学生和班级数据！")
    confirm = input("确认要重置数据库吗？请输入 'RESET' 确认: ").strip()
    
    if confirm != 'RESET':
        print("❌ 操作已取消")
        return
    
    # 执行重置
    if reset_database():
        print("\n🎉 数据库重置完成！")
        print("💡 提示：现在可以使用智能导入功能重新导入学生数据")
    else:
        print("\n❌ 数据库重置失败")

if __name__ == "__main__":
    main()