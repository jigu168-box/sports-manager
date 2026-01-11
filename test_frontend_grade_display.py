#!/usr/bin/env python3
"""
测试前端班级管理页面的年级显示
"""

import requests
import json
import time

def test_frontend_grade_display():
    """测试前端年级显示"""
    print("=== 测试前端班级管理页面年级显示 ===")
    
    try:
        # 1. 登录获取token
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_data = {
            "username": "admin_user",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            return
        
        token = response.json().get("access_token")
        print("✅ 登录成功")
        
        # 2. 调用班级API
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        classes_url = "http://localhost:8001/api/v1/classes/"
        response = requests.get(classes_url, headers=headers)
        
        if response.status_code != 200:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            print(f"响应: {response.text}")
            return
        
        result = response.json()
        classes = result.get('items', [])
        
        print(f"\n📊 API返回 {len(classes)} 个班级")
        print("=" * 80)
        print(f"{'ID':>3} | {'年级':^10} | {'班级名称':^15} | {'学生人数':^8} | {'状态':^6}")
        print("-" * 80)
        
        grade_issues = []
        
        for cls in classes[:15]:  # 显示前15个
            class_id = cls.get('id')
            grade = cls.get('grade', '')
            class_name = cls.get('className', '')
            student_count = cls.get('currentStudentCount', 0)
            status = cls.get('status', '')
            
            print(f"{class_id:>3} | {grade:^10} | {class_name:^15} | {student_count:^8} | {status:^6}")
            
            # 检查年级是否为编码格式
            if grade and (grade.isdigit() or grade in ["11", "12", "13", "14", "15", "16", "21", "22", "23"]):
                grade_issues.append({
                    'id': class_id,
                    'grade': grade,
                    'class_name': class_name
                })
        
        print("=" * 80)
        
        # 3. 分析年级显示问题
        if grade_issues:
            print(f"\n⚠️  发现 {len(grade_issues)} 个班级的年级显示为编码格式:")
            print("班级ID | 年级编码 | 班级名称")
            print("-" * 40)
            for issue in grade_issues:
                print(f"{issue['id']:>6} | {issue['grade']:^8} | {issue['class_name']}")
            
            print(f"\n🔍 问题分析:")
            print("- 前端接收到的API数据中年级字段为编码格式")
            print("- 需要在后端API或前端显示时进行转换")
        else:
            print("\n✅ 所有班级的年级显示正常（中文格式）")
        
        # 4. 检查具体的API响应数据
        print(f"\n🔍 API响应数据示例:")
        if classes:
            sample_class = classes[0]
            print(json.dumps(sample_class, indent=2, ensure_ascii=False))
        
        return len(grade_issues) == 0
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务正在运行")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def check_database_grade_data():
    """检查数据库中的年级数据"""
    print("\n=== 检查数据库中的年级数据 ===")
    
    try:
        import sqlite3
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 查询班级表中的年级数据
        cursor.execute('SELECT id, class_name, grade FROM classes ORDER BY id LIMIT 10')
        classes = cursor.fetchall()
        
        print("数据库中的年级数据:")
        print("ID | 班级名称 | 年级")
        print("-" * 30)
        
        for cls in classes:
            class_id, class_name, grade = cls
            print(f"{class_id:2d} | {class_name:10s} | {grade}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查数据库失败: {str(e)}")

if __name__ == "__main__":
    check_database_grade_data()
    success = test_frontend_grade_display()
    
    if not success:
        print("\n❌ 前端年级显示存在问题，需要修复")
    else:
        print("\n✅ 前端年级显示正常")