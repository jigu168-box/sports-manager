#!/usr/bin/env python3
"""
测试学生API响应数据结构
检查后端返回的学生数据是否包含正确的年级编号
"""

import requests
import json

def test_student_api_response():
    """测试学生API响应"""
    
    print("=== 测试学生API响应数据结构 ===")
    
    # API配置
    base_url = "http://localhost:8001"
    
    # 1. 先登录获取token
    print("\n1. 登录获取token...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print(f"✅ 登录成功，token: {token[:20]}...")
        else:
            print(f"❌ 登录失败: {login_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 登录请求失败: {e}")
        return False
    
    # 2. 获取学生列表
    print("\n2. 获取学生列表...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        students_response = requests.get(f"{base_url}/api/v2/academic/students", headers=headers)
        if students_response.status_code == 200:
            students_data = students_response.json()
            print(f"✅ 获取学生数据成功")
            print(f"   总数: {students_data.get('total', 0)}")
            print(f"   当前页: {students_data.get('page', 0)}")
            print(f"   每页大小: {students_data.get('page_size', 0)}")
            
            # 3. 分析学生数据结构
            items = students_data.get('items', [])
            if items:
                print(f"\n3. 学生数据结构分析 (前3条):")
                for i, student in enumerate(items[:3]):
                    print(f"\n  学生 {i+1}:")
                    print(f"    ID: {student.get('id')}")
                    print(f"    姓名: {student.get('real_name')}")
                    print(f"    年级编号: {student.get('grade_code')}")
                    print(f"    班级编号: {student.get('class_code')}")
                    print(f"    班级名称: {student.get('class_name')}")
                    print(f"    性别: {student.get('gender')}")
                    print(f"    状态: {student.get('status')}")
                    print(f"    民族: {student.get('ethnicity')}")
                
                # 4. 统计年级编号分布
                print(f"\n4. 年级编号分布统计:")
                grade_stats = {}
                for student in items:
                    grade_code = student.get('grade_code')
                    if grade_code:
                        grade_stats[grade_code] = grade_stats.get(grade_code, 0) + 1
                    else:
                        grade_stats['未分配'] = grade_stats.get('未分配', 0) + 1
                
                for grade, count in sorted(grade_stats.items()):
                    print(f"    {grade}: {count} 人")
                
                # 5. 检查数据完整性
                print(f"\n5. 数据完整性检查:")
                total_students = len(items)
                students_with_grade = sum(1 for s in items if s.get('grade_code'))
                students_with_class = sum(1 for s in items if s.get('class_code'))
                students_with_gender = sum(1 for s in items if s.get('gender'))
                
                print(f"    总学生数: {total_students}")
                print(f"    有年级编号: {students_with_grade} ({students_with_grade/total_students*100:.1f}%)")
                print(f"    有班级编号: {students_with_class} ({students_with_class/total_students*100:.1f}%)")
                print(f"    有性别信息: {students_with_gender} ({students_with_gender/total_students*100:.1f}%)")
                
            else:
                print("❌ 没有学生数据")
                
        else:
            print(f"❌ 获取学生数据失败: {students_response.status_code}")
            print(f"   响应: {students_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 获取学生数据请求失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_student_api_response()