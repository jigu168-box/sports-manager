#!/usr/bin/env python3
"""
调试导入事务问题
"""

import sys
import os
import pandas as pd
import requests
import json

def debug_import_transaction():
    """调试导入事务问题"""
    print("=" * 60)
    print("调试导入事务问题")
    print("=" * 60)
    
    # 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 1. 检查导入前的状态
        print("1. 导入前的数据库状态")
        print("-" * 40)
        
        # 直接查询数据库
        sys.path.insert(0, 'backend')
        from database import get_db
        from models import Student, Class, StudentClassRelation
        
        db_gen = get_db()
        db = next(db_gen)
        
        students_before = db.query(Student).all()
        classes_before = db.query(Class).all()
        relations_before = db.query(StudentClassRelation).all()
        
        print(f"导入前 - 学生: {len(students_before)}, 班级: {len(classes_before)}, 关联: {len(relations_before)}")
        
        for student in students_before:
            print(f"  学生: {student.real_name} (ID: {student.id}, 学籍号: {student.student_no})")
        
        db.close()
        
        # 2. 执行导入
        print("\n2. 执行导入")
        print("-" * 40)
        
        # 创建新的测试数据（不同的姓名）
        test_data = [{
            "姓名": "新导入学生",
            "学籍号": "22011",  # 使用不同的学籍号
            "性别": "女",
            "民族": "汉族"
        }]
        
        df = pd.DataFrame(test_data)
        excel_file = "debug_transaction.xlsx"
        df.to_excel(excel_file, index=False)
        
        # 上传文件
        with open(excel_file, 'rb') as f:
            files = {'file': (excel_file, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            response = requests.post(
                f"{base_url}/api/v2/academic/students/upload-file",
                headers=headers,
                files=files
            )
        
        students_data = response.json().get('students', [])
        print(f"解析到学生数据: {students_data}")
        
        # 批量导入
        import_data = {
            "students": students_data,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data
        )
        
        result = response.json()
        print(f"导入结果: {result}")
        
        # 3. 检查导入后的状态
        print("\n3. 导入后的数据库状态")
        print("-" * 40)
        
        # 直接查询数据库
        db_gen = get_db()
        db = next(db_gen)
        
        students_after = db.query(Student).all()
        classes_after = db.query(Class).all()
        relations_after = db.query(StudentClassRelation).all()
        
        print(f"导入后 - 学生: {len(students_after)}, 班级: {len(classes_after)}, 关联: {len(relations_after)}")
        
        print("\n所有学生:")
        for student in students_after:
            print(f"  学生: {student.real_name} (ID: {student.id}, 学籍号: {student.student_no})")
        
        print("\n所有班级:")
        for cls in classes_after:
            print(f"  班级: {cls.class_name} (ID: {cls.id}, 编号: {cls.class_code})")
        
        print("\n所有关联:")
        for relation in relations_after:
            print(f"  关联: 学生ID={relation.student_id} -> 班级ID={relation.class_id} (当前: {relation.is_current})")
        
        db.close()
        
        # 4. 检查API响应
        print("\n4. API响应")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/v2/academic/students/", headers=headers)
        
        if response.status_code == 200:
            api_result = response.json()
            api_students = api_result.get('items', [])
            
            print(f"API返回学生数: {len(api_students)}")
            
            for student in api_students:
                print(f"  API学生: {student.get('name', 'Unknown')}")
                print(f"    学籍号: {student.get('student_no', 'Unknown')}")
                print(f"    班级名称: {student.get('class_name', 'None')}")
                print(f"    年级: {student.get('grade', 'None')}")
        
        # 清理
        try:
            os.remove(excel_file)
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_import_transaction()