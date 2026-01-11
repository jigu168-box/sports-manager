#!/usr/bin/env python3
"""
调试学生API问题
"""

import sqlite3
import traceback

def debug_students_api():
    """调试学生API问题"""
    print("=== 调试学生API问题 ===")
    
    try:
        # 1. 检查数据库连接
        print("1. 检查数据库连接...")
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查students表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='students'")
        students_table = cursor.fetchone()
        
        if students_table:
            print("✅ students表存在")
            
            # 检查学生数据
            cursor.execute("SELECT COUNT(*) FROM students")
            student_count = cursor.fetchone()[0]
            print(f"📊 学生总数: {student_count}")
            
            if student_count > 0:
                cursor.execute("SELECT id, real_name, student_no, gender, birth_date FROM students LIMIT 5")
                students = cursor.fetchall()
                print("前5个学生:")
                for student in students:
                    print(f"  ID: {student[0]}, 姓名: {student[1]}, 学号: {student[2]}")
        else:
            print("❌ students表不存在")
        
        conn.close()
        
        # 2. 检查依赖模块
        print("\n2. 检查依赖模块...")
        
        try:
            from backend.database import get_db
            print("✅ database模块正常")
        except Exception as e:
            print(f"❌ database模块错误: {e}")
        
        try:
            from backend.models import Student
            print("✅ models模块正常")
        except Exception as e:
            print(f"❌ models模块错误: {e}")
        
        try:
            from backend.crud import student_crud
            print("✅ crud模块正常")
        except Exception as e:
            print(f"❌ crud模块错误: {e}")
        
        # 3. 测试学生CRUD操作
        print("\n3. 测试学生CRUD操作...")
        
        try:
            from backend.database import SessionLocal
            from backend.crud import student_crud
            
            db = SessionLocal()
            
            # 测试获取学生列表
            students, total = student_crud.get_students(db, skip=0, limit=10)
            print(f"✅ CRUD获取学生成功: {total} 个学生")
            
            db.close()
            
        except Exception as e:
            print(f"❌ CRUD操作失败: {e}")
            traceback.print_exc()
        
        # 4. 检查路由文件
        print("\n4. 检查路由文件...")
        
        try:
            import sys
            import os
            sys.path.append(os.path.join(os.getcwd(), 'backend'))
            
            from routes.students import router
            print("✅ 学生路由模块正常")
            
            # 检查路由端点
            routes = []
            for route in router.routes:
                if hasattr(route, 'path') and hasattr(route, 'methods'):
                    routes.append(f"{list(route.methods)[0]} {route.path}")
            
            print("学生路由端点:")
            for route in routes:
                print(f"  {route}")
                
        except Exception as e:
            print(f"❌ 路由模块错误: {e}")
            traceback.print_exc()
        
    except Exception as e:
        print(f"❌ 调试失败: {str(e)}")
        traceback.print_exc()

if __name__ == "__main__":
    debug_students_api()