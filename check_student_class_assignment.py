#!/usr/bin/env python3
"""
检查学生陈一凡的班级分配情况
"""

import sqlite3
import requests
import json

def check_database_directly():
    """直接检查数据库中的数据"""
    print("=== 直接检查数据库 ===")
    
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()
    
    # 1. 查找学生陈一凡
    cursor.execute("SELECT id, real_name FROM students WHERE real_name = '陈一凡'")
    student = cursor.fetchone()
    
    if student:
        student_id, student_name = student
        print(f"找到学生: {student_name} (ID: {student_id})")
        
        # 2. 查找该学生的班级关联
        cursor.execute("""
        SELECT scr.class_id, scr.is_current, scr.academic_year, c.class_code, c.class_name, c.grade_code, c.grade
        FROM student_class_relations scr
        LEFT JOIN classes c ON scr.class_id = c.id
        WHERE scr.student_id = ?
        ORDER BY scr.created_at DESC
        """, (student_id,))
        
        relations = cursor.fetchall()
        
        print(f"\n学生 {student_name} 的班级关联记录:")
        print("班级ID | 是否当前 | 学年 | 班级编号 | 班级名称 | 年级编号 | 年级")
        print("-" * 80)
        
        for rel in relations:
            class_id, is_current, academic_year, class_code, class_name, grade_code, grade = rel
            current_status = "是" if is_current == 1 else "否"
            print(f"{class_id:6d} | {current_status:8s} | {academic_year or 'N/A':9s} | {class_code or 'N/A':8s} | {class_name or 'N/A':10s} | {grade_code or 'N/A':8s} | {grade or 'N/A'}")
        
        # 3. 查找当前有效的班级关联
        cursor.execute("""
        SELECT c.id, c.class_code, c.class_name, c.grade_code, c.grade
        FROM student_class_relations scr
        JOIN classes c ON scr.class_id = c.id
        WHERE scr.student_id = ? AND scr.is_current = 1
        """, (student_id,))
        
        current_class = cursor.fetchone()
        
        if current_class:
            class_id, class_code, class_name, grade_code, grade = current_class
            print(f"\n当前有效班级: {class_name} (编号: {class_code}, 年级: {grade})")
        else:
            print(f"\n⚠️  学生 {student_name} 没有当前有效的班级关联")
    else:
        print("❌ 未找到学生陈一凡")
    
    conn.close()

def check_api_response():
    """检查API返回的数据"""
    print("\n=== 检查API返回数据 ===")
    
    # 登录获取token
    login_data = {"username": "admin", "password": "admin123"}
    response = requests.post("http://localhost:8001/api/v2/auth/login", json=login_data)
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 获取学生数据，搜索陈一凡
        students_response = requests.get(
            "http://localhost:8001/api/v2/academic/students?search=陈一凡", 
            headers=headers
        )
        
        if students_response.status_code == 200:
            students_data = students_response.json()
            students = students_data.get("items", [])
            
            print("API返回的陈一凡信息:")
            for student in students:
                if student.get('real_name') == '陈一凡':
                    print(f"姓名: {student.get('real_name')}")
                    print(f"学生ID: {student.get('id')}")
                    print(f"班级ID: {student.get('class_id')}")
                    print(f"年级编号: {student.get('grade_code')}")
                    print(f"班级编号: {student.get('class_code')}")
                    print(f"班级名称: {student.get('class_name')}")
                    print(f"年级名称: {student.get('grade')}")
                    break
        else:
            print(f"API请求失败: {students_response.text}")
    else:
        print(f"登录失败: {response.text}")

def check_all_classes():
    """检查所有班级的编号"""
    print("\n=== 检查所有班级编号 ===")
    
    conn = sqlite3.connect('backend/sports_teaching.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, class_code, class_name, grade_code, grade FROM classes ORDER BY class_code")
    classes = cursor.fetchall()
    
    print("所有班级:")
    print("ID | 班级编号 | 班级名称 | 年级编号 | 年级")
    print("-" * 50)
    
    for cls in classes:
        class_id, class_code, class_name, grade_code, grade = cls
        print(f"{class_id:2d} | {class_code or 'N/A':8s} | {class_name or 'N/A':10s} | {grade_code or 'N/A':8s} | {grade or 'N/A'}")
    
    conn.close()

def main():
    """主函数"""
    print("学生班级分配检查工具")
    print("=" * 60)
    
    check_database_directly()
    check_api_response()
    check_all_classes()
    
    print("\n" + "=" * 60)
    print("检查完成")

if __name__ == "__main__":
    main()