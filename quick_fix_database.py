#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速修复数据库混乱问题 - 带超时功能
"""

import os
import sqlite3
import signal
import sys
from pathlib import Path

class TimeoutError(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutError("操作超时")

def with_timeout(seconds):
    """装饰器：为函数添加超时功能"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Windows不支持signal.alarm，使用try-except处理
            try:
                if os.name != 'nt':  # 非Windows系统
                    signal.signal(signal.SIGALRM, timeout_handler)
                    signal.alarm(seconds)
                
                result = func(*args, **kwargs)
                
                if os.name != 'nt':
                    signal.alarm(0)  # 取消超时
                
                return result
            except TimeoutError:
                print(f"⏰ 操作超时 ({seconds}秒)")
                return False
            except Exception as e:
                print(f"❌ 操作失败: {str(e)}")
                return False
        return wrapper
    return decorator

@with_timeout(10)
def reset_database(db_path):
    """重置单个数据库 - 10秒超时"""
    print(f"🔄 重置数据库: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"  ⚠️  文件不存在: {db_path}")
        return True
    
    conn = sqlite3.connect(db_path, timeout=5.0)  # 5秒连接超时
    cursor = conn.cursor()
    
    # 快速重置
    cursor.execute("DELETE FROM student_class_relations")
    relations = cursor.rowcount
    
    cursor.execute("DELETE FROM students")
    students = cursor.rowcount
    
    cursor.execute("DELETE FROM classes")
    classes = cursor.rowcount
    
    cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')")
    
    conn.commit()
    conn.close()
    
    print(f"  ✅ 删除: 学生{students}, 班级{classes}, 关系{relations}")
    return True

@with_timeout(5)
def delete_file_safe(file_path):
    """安全删除文件 - 5秒超时"""
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"  ✅ 删除文件: {file_path}")
            return True
        except Exception as e:
            print(f"  ❌ 删除失败: {file_path} - {str(e)}")
            return False
    else:
        print(f"  ℹ️  文件不存在: {file_path}")
        return True

def main():
    print("🚀 快速数据库修复工具 (带超时保护)")
    print("=" * 50)
    
    # 步骤1: 重置backend目录的数据库
    print("\n📊 步骤1: 重置backend数据库...")
    backend_db = "backend/sports_teaching.db"
    if reset_database(backend_db):
        print("✅ Backend数据库重置成功")
    else:
        print("❌ Backend数据库重置失败")
    
    # 步骤2: 删除多余的数据库文件
    print("\n🗑️  步骤2: 删除多余文件...")
    extra_files = [
        "backend/sports_teaching.db",
        "backend - 副本/sports_teaching.db"
    ]
    
    for file_path in extra_files:
        delete_file_safe(file_path)
    
    # 步骤3: 验证主数据库状态
    print("\n✅ 步骤3: 验证主数据库...")
    main_db = "sports_teaching.db"
    
    if os.path.exists(main_db):
        try:
            conn = sqlite3.connect(main_db, timeout=3.0)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM students")
            students = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM classes")
            classes = cursor.fetchone()[0]
            
            conn.close()
            
            print(f"📊 主数据库状态: 学生{students}, 班级{classes}")
            
            if students == 0 and classes == 0:
                print("✅ 数据库已完全清空")
            else:
                print("⚠️  数据库可能还有数据")
                
        except Exception as e:
            print(f"❌ 验证失败: {str(e)}")
    else:
        print("❌ 主数据库文件不存在")
    
    print("\n" + "=" * 50)
    print("🎉 修复完成！")
    print("💡 建议:")
    print("   1. 重启后端服务")
    print("   2. 刷新V2页面")
    print("   3. 现在应该显示0个学生")
    print("   4. 永久删除按钮应该正常工作")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️  用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {str(e)}")
    finally:
        print("程序结束")