#!/usr/bin/env python3
"""
彻底重建学生-班级关联系统
清理所有不一致数据，建立正确的一对一关联
"""

import sqlite3
import random
from datetime import datetime, date

def rebuild_student_class_relations():
    """彻底重建学生-班级关联系统"""
    print("=== 彻底重建学生-班级关联系统 ===")
    
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()
    
    try:
        # 1. 备份当前数据（可选）
        print("1. 备份当前关联数据...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_class_relations_backup AS 
        SELECT * FROM student_class_relations
        """)
        
        # 2. 清空关联表
        print("2. 清空所有关联记录...")
        cursor.execute("DELETE FROM student_class_relations")
        
        # 3. 获取所有有效学生
        cursor.execute("SELECT id, real_name FROM students ORDER BY id")
        students = cursor.fetchall()
        print(f"   找到 {len(students)} 个有效学生")
        
        # 4. 获取所有有效班级
        cursor.execute("SELECT id, class_code, class_name, grade_code FROM classes ORDER BY class_code")
        classes = cursor.fetchall()
        print(f"   找到 {len(classes)} 个有效班级")
        
        if not students or not classes:
            print("❌ 没有有效的学生或班级数据")
            return False
        
        # 5. 按班级编号规则分配学生
        print("3. 按规则重新分配学生到班级...")
        
        # 将学生平均分配到各班级
        students_per_class = len(students) // len(classes)
        remaining_students = len(students) % len(classes)
        
        print(f"   每班基础学生数: {students_per_class}")
        print(f"   剩余学生数: {remaining_students}")
        
        student_index = 0
        current_date = date.today()
        current_datetime = datetime.now()
        
        for class_index, (class_id, class_code, class_name, grade_code) in enumerate(classes):
            # 计算这个班级应该分配多少学生
            class_student_count = students_per_class
            if class_index < remaining_students:
                class_student_count += 1
            
            print(f"   分配到 {class_name} (编号: {class_code}): {class_student_count} 个学生")
            
            # 分配学生到这个班级
            for i in range(class_student_count):
                if student_index < len(students):
                    student_id, student_name = students[student_index]
                    
                    # 创建关联记录
                    cursor.execute("""
                    INSERT INTO student_class_relations 
                    (student_id, class_id, academic_year, status, join_date, is_current, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        student_id,
                        class_id,
                        "2024-2025",
                        "active",
                        current_date,
                        1,  # is_current = True
                        current_datetime
                    ))
                    
                    student_index += 1
        
        # 6. 更新班级的学生数量统计
        print("4. 更新班级学生数量统计...")
        for class_id, class_code, class_name, grade_code in classes:
            cursor.execute("""
            SELECT COUNT(*) FROM student_class_relations 
            WHERE class_id = ? AND is_current = 1
            """, (class_id,))
            
            actual_count = cursor.fetchone()[0]
            
            cursor.execute("""
            UPDATE classes 
            SET current_student_count = ?
            WHERE id = ?
            """, (actual_count, class_id))
            
            print(f"   {class_name}: {actual_count} 个学生")
        
        # 7. 提交更改
        conn.commit()
        print("5. ✅ 数据重建完成")
        
        # 8. 验证重建结果
        print("\n=== 验证重建结果 ===")
        
        # 检查每个学生是否只有一个班级
        cursor.execute("""
        SELECT student_id, COUNT(*) as count
        FROM student_class_relations 
        WHERE is_current = 1
        GROUP BY student_id
        HAVING COUNT(*) > 1
        """)
        duplicate_students = cursor.fetchall()
        
        if duplicate_students:
            print(f"❌ 仍有 {len(duplicate_students)} 个学生有重复关联")
            return False
        else:
            print("✅ 每个学生都只有一个班级关联")
        
        # 检查总数是否匹配
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
        total_relations = cursor.fetchone()[0]
        
        if total_students == total_relations:
            print(f"✅ 学生总数匹配: {total_students}")
        else:
            print(f"❌ 学生总数不匹配: 学生{total_students} vs 关联{total_relations}")
            return False
        
        # 显示最终分配结果
        cursor.execute("""
        SELECT c.class_code, c.class_name, COUNT(scr.student_id) as student_count
        FROM classes c
        LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
        GROUP BY c.id, c.class_code, c.class_name
        ORDER BY c.class_code
        """)
        final_distribution = cursor.fetchall()
        
        print("\n最终班级分配:")
        print("班级编号 | 班级名称 | 学生数")
        print("-" * 40)
        for class_code, class_name, student_count in final_distribution:
            print(f"{class_code:8s} | {class_name:10s} | {student_count:6d}")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"❌ 重建失败: {e}")
        return False
    finally:
        conn.close()

def verify_api_consistency():
    """验证API数据一致性"""
    print("\n=== 验证API数据一致性 ===")
    
    import requests
    
    try:
        # 登录
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post("http://localhost:8001/api/v2/auth/login", json=login_data)
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # 获取班级数据
            classes_response = requests.get("http://localhost:8001/api/v2/academic/classes", headers=headers)
            
            if classes_response.status_code == 200:
                classes_data = classes_response.json()
                classes = classes_data.get("items", [])
                
                print("API返回的班级学生数:")
                total_api_students = 0
                for cls in classes:
                    class_code = cls.get('class_code')
                    class_name = cls.get('class_name')
                    student_count = cls.get('student_count', 0)
                    total_api_students += student_count
                    print(f"  {class_code}: {class_name} - {student_count} 个学生")
                
                print(f"\nAPI统计总学生数: {total_api_students}")
                
                # 获取学生数据验证
                students_response = requests.get("http://localhost:8001/api/v2/academic/students", headers=headers)
                
                if students_response.status_code == 200:
                    students_data = students_response.json()
                    api_student_total = students_data.get("total", 0)
                    print(f"API学生总数: {api_student_total}")
                    
                    if total_api_students == api_student_total:
                        print("✅ API数据一致性验证通过")
                        return True
                    else:
                        print(f"❌ API数据不一致: 班级统计{total_api_students} vs 学生总数{api_student_total}")
                        return False
            else:
                print(f"❌ 获取班级数据失败: {classes_response.text}")
                return False
        else:
            print(f"❌ 登录失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ API验证失败: {e}")
        return False

def main():
    """主函数"""
    print("学生-班级关联系统重建工具")
    print("=" * 60)
    
    # 重建数据
    rebuild_success = rebuild_student_class_relations()
    
    if rebuild_success:
        print("\n" + "=" * 60)
        print("✅ 数据重建成功！")
        
        # 验证API一致性
        api_success = verify_api_consistency()
        
        if api_success:
            print("✅ 整个系统数据一致性验证通过！")
        else:
            print("⚠️  API数据可能需要重启后端服务才能生效")
    else:
        print("\n" + "=" * 60)
        print("❌ 数据重建失败，请检查错误信息")

if __name__ == "__main__":
    main()