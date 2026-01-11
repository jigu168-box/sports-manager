#!/usr/bin/env python3
"""
测试学生API分页，获取所有学生数据
"""

import requests
import json

def test_all_students_pagination():
    """测试获取所有学生数据"""
    
    print("=== 测试学生API分页获取所有数据 ===")
    
    # API配置
    base_url = "http://localhost:8001"
    
    # 1. 登录
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False
    
    # 2. 获取所有学生数据
    print("\n获取所有学生数据...")
    
    all_students = []
    page = 1
    page_size = 100
    
    try:
        while True:
            print(f"  获取第 {page} 页...")
            students_response = requests.get(
                f"{base_url}/api/v2/academic/students?page={page}&page_size={page_size}", 
                headers=headers
            )
            
            if students_response.status_code == 200:
                students_data = students_response.json()
                items = students_data.get('items', [])
                
                if not items:
                    break
                
                all_students.extend(items)
                print(f"    获取到 {len(items)} 个学生")
                
                # 检查是否还有更多页
                total = students_data.get('total', 0)
                current_count = len(all_students)
                
                if current_count >= total:
                    break
                
                page += 1
            else:
                print(f"❌ 获取第 {page} 页失败: {students_response.status_code}")
                break
        
        print(f"\n总共获取到 {len(all_students)} 个学生")
        
        # 3. 分析年级分布
        print(f"\n年级分布分析:")
        grade_stats = {}
        class_stats = {}
        gender_stats = {'male': 0, 'female': 0}
        
        for student in all_students:
            # 年级统计
            grade_code = student.get('grade_code')
            if grade_code:
                grade_stats[grade_code] = grade_stats.get(grade_code, 0) + 1
            else:
                grade_stats['未分配'] = grade_stats.get('未分配', 0) + 1
            
            # 班级统计
            class_code = student.get('class_code')
            if class_code:
                class_stats[class_code] = class_stats.get(class_code, 0) + 1
            
            # 性别统计
            gender = student.get('gender')
            if gender in gender_stats:
                gender_stats[gender] += 1
        
        print(f"年级分布:")
        for grade, count in sorted(grade_stats.items()):
            print(f"  年级 {grade}: {count} 人")
        
        print(f"\n班级分布:")
        for class_code, count in sorted(class_stats.items()):
            print(f"  班级 {class_code}: {count} 人")
        
        print(f"\n性别分布:")
        for gender, count in gender_stats.items():
            print(f"  {gender}: {count} 人")
        
        # 4. 检查年级12的学生样本
        print(f"\n年级12的学生样本:")
        grade_12_students = [s for s in all_students if s.get('grade_code') == '12']
        
        if grade_12_students:
            print(f"找到 {len(grade_12_students)} 个年级12的学生:")
            for i, student in enumerate(grade_12_students[:5]):  # 显示前5个
                print(f"  {i+1}. {student.get('real_name')} - 班级: {student.get('class_code')} ({student.get('class_name')})")
        else:
            print("没有找到年级12的学生")
        
        return True
        
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

if __name__ == "__main__":
    test_all_students_pagination()