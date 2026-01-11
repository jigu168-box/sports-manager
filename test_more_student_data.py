#!/usr/bin/env python3
"""
测试更多学生数据，检查年级分布
"""

import requests
import json

def test_more_student_data():
    """测试更多学生数据"""
    
    print("=== 测试更多学生数据 ===")
    
    # API配置
    base_url = "http://localhost:8001"
    
    # 1. 先登录获取token
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False
    
    # 2. 获取更多学生数据
    print("\n获取更多学生数据...")
    
    try:
        # 获取前100个学生
        students_response = requests.get(f"{base_url}/api/v2/academic/students?page_size=100", headers=headers)
        if students_response.status_code == 200:
            students_data = students_response.json()
            items = students_data.get('items', [])
            
            print(f"获取到 {len(items)} 个学生数据")
            
            # 统计年级编号分布
            grade_stats = {}
            class_stats = {}
            
            for student in items:
                grade_code = student.get('grade_code')
                class_code = student.get('class_code')
                
                if grade_code:
                    grade_stats[grade_code] = grade_stats.get(grade_code, 0) + 1
                else:
                    grade_stats['未分配'] = grade_stats.get('未分配', 0) + 1
                
                if class_code:
                    class_stats[class_code] = class_stats.get(class_code, 0) + 1
                else:
                    class_stats['未分配'] = class_stats.get('未分配', 0) + 1
            
            print(f"\n年级编号分布:")
            for grade, count in sorted(grade_stats.items()):
                print(f"  {grade}: {count} 人")
            
            print(f"\n班级编号分布 (前10个):")
            sorted_classes = sorted(class_stats.items(), key=lambda x: x[1], reverse=True)
            for class_code, count in sorted_classes[:10]:
                print(f"  {class_code}: {count} 人")
            
            # 检查是否所有学生都在同一个班级
            if len(class_stats) == 1:
                print(f"\n⚠️  所有学生都在同一个班级: {list(class_stats.keys())[0]}")
            elif len(grade_stats) == 1 and '未分配' not in grade_stats:
                print(f"\n⚠️  所有学生都在同一个年级: {list(grade_stats.keys())[0]}")
            
            # 显示一些不同班级的学生样本
            print(f"\n学生样本 (按班级分组):")
            class_samples = {}
            for student in items[:20]:  # 只看前20个
                class_code = student.get('class_code', '未分配')
                if class_code not in class_samples:
                    class_samples[class_code] = []
                if len(class_samples[class_code]) < 2:  # 每个班级最多显示2个学生
                    class_samples[class_code].append(student)
            
            for class_code, students in class_samples.items():
                print(f"\n  班级 {class_code}:")
                for student in students:
                    print(f"    - {student.get('real_name')}: 年级{student.get('grade_code')}, 性别{student.get('gender')}")
                    
        else:
            print(f"❌ 获取学生数据失败: {students_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_more_student_data()