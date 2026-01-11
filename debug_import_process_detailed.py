#!/usr/bin/env python3
"""
详细调试导入过程
"""

import sys
import os
import pandas as pd
import requests
import json

def debug_import_process():
    """详细调试导入过程"""
    print("=" * 60)
    print("详细调试导入过程")
    print("=" * 60)
    
    # 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return False
        
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        # 1. 清空数据
        print("1. 清空现有数据")
        print("-" * 40)
        
        response = requests.delete(
            f"{base_url}/api/v2/academic/students/all/permanent",
            headers=headers
        )
        
        if response.status_code == 200:
            print("✅ 数据清空成功")
        else:
            print(f"⚠️  数据清空失败: {response.status_code}")
        
        # 2. 创建测试数据（只测试一个学生）
        print("\n2. 创建测试数据")
        print("-" * 40)
        
        test_data = [{
            "姓名": "测试学生V1",
            "学籍号": "11011",  # 一年级主校区1班
            "性别": "男",
            "民族": "汉族"
        }]
        
        df = pd.DataFrame(test_data)
        excel_file = "debug_single_import.xlsx"
        df.to_excel(excel_file, index=False)
        
        print(f"✅ 创建测试文件: {excel_file}")
        
        # 3. 上传文件
        print("\n3. 上传文件")
        print("-" * 40)
        
        with open(excel_file, 'rb') as f:
            files = {'file': (excel_file, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            response = requests.post(
                f"{base_url}/api/v2/academic/students/upload-file",
                headers=headers,
                files=files
            )
        
        if response.status_code != 200:
            print(f"❌ 文件上传失败: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        students_data = result.get('students', [])
        print(f"✅ 文件上传成功，解析到 {len(students_data)} 个学生")
        
        # 显示解析后的学生数据
        print("解析后的学生数据:")
        for student in students_data:
            print(f"  {json.dumps(student, indent=2, ensure_ascii=False)}")
        
        # 4. 批量导入（启用详细日志）
        print("\n4. 批量导入")
        print("-" * 40)
        
        import_data = {
            "students": students_data,
            "mode": "incremental",
            "auto_create_classes": True
        }
        
        print(f"导入请求数据:")
        print(f"  {json.dumps(import_data, indent=2, ensure_ascii=False)}")
        
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data
        )
        
        if response.status_code != 200:
            print(f"❌ 批量导入失败: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        print(f"✅ 批量导入响应:")
        print(f"  {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        # 5. 立即检查数据库状态
        print("\n5. 检查导入后的数据库状态")
        print("-" * 40)
        
        # 检查学生
        response = requests.get(f"{base_url}/api/v2/academic/students/", headers=headers)
        
        if response.status_code == 200:
            students_result = response.json()
            students = students_result.get('items', [])
            
            print(f"学生数据 ({len(students)} 个):")
            for student in students:
                print(f"  学生: {student.get('name', 'Unknown')}")
                print(f"    学籍号: {student.get('student_no', 'Unknown')}")
                print(f"    班级ID: {student.get('class_id', 'None')}")
                print(f"    班级名称: {student.get('class_name', 'None')}")
                print(f"    年级: {student.get('grade', 'None')}")
                print(f"    年级编号: {student.get('grade_code', 'None')}")
                print(f"    班级编号: {student.get('class_code', 'None')}")
        else:
            print(f"❌ 获取学生数据失败: {response.status_code}")
        
        # 检查班级
        response = requests.get(f"{base_url}/api/v2/academic/classes/", headers=headers)
        
        if response.status_code == 200:
            classes_result = response.json()
            classes = classes_result.get('items', [])
            
            print(f"\n班级数据 ({len(classes)} 个):")
            for cls in classes:
                print(f"  班级: {cls.get('class_name', 'Unknown')}")
                print(f"    班级ID: {cls.get('id', 'Unknown')}")
                print(f"    班级编号: {cls.get('class_code', 'Unknown')}")
                print(f"    年级编号: {cls.get('grade_code', 'Unknown')}")
                print(f"    年级名称: {cls.get('grade', 'Unknown')}")
                print(f"    学生数量: {cls.get('current_student_count', 0)}")
        else:
            print(f"❌ 获取班级数据失败: {response.status_code}")
        
        # 检查统计信息
        response = requests.get(f"{base_url}/api/v2/academic/students/statistics", headers=headers)
        
        if response.status_code == 200:
            stats_result = response.json()
            
            print(f"\n统计信息:")
            print(f"  {json.dumps(stats_result, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ 获取统计信息失败: {response.status_code}")
        
        # 6. 检查后端数据库文件
        print("\n6. 检查后端数据库文件")
        print("-" * 40)
        
        # 使用Python直接查询数据库
        try:
            sys.path.insert(0, 'backend')
            from database import get_db
            from models import Student, Class, StudentClassRelation
            
            db_gen = get_db()
            db = next(db_gen)
            
            # 查询学生
            students = db.query(Student).all()
            print(f"数据库中的学生 ({len(students)} 个):")
            for student in students:
                print(f"  - ID: {student.id}, 姓名: {student.real_name}, 学籍号: {student.student_no}")
            
            # 查询班级
            classes = db.query(Class).all()
            print(f"\n数据库中的班级 ({len(classes)} 个):")
            for cls in classes:
                print(f"  - ID: {cls.id}, 班级名称: {cls.class_name}, 班级编号: {cls.class_code}")
                print(f"    年级编号: {cls.grade_code}, 年级名称: {cls.grade}")
            
            # 查询关联
            relations = db.query(StudentClassRelation).all()
            print(f"\n数据库中的学生-班级关联 ({len(relations)} 个):")
            for relation in relations:
                print(f"  - 学生ID: {relation.student_id}, 班级ID: {relation.class_id}, 当前: {relation.is_current}")
            
            db.close()
            
        except Exception as e:
            print(f"❌ 直接数据库查询失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 清理测试文件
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
    debug_import_process()