#!/usr/bin/env python3
"""
调试学生与班级的关联关系
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def debug_class_relationship():
    """调试班级关系"""
    session = requests.Session()
    
    print("🔍 调试学生与班级的关联关系")
    print("=" * 50)
    
    # 1. 管理员登录
    print("1. 管理员登录...")
    login_data = {"username": "admin", "password": "admin123"}
    response = session.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code}")
        return False
        
    token = response.json()["access_token"]
    session.headers.update({"Authorization": f"Bearer {token}"})
    print("✅ 登录成功")
    
    # 2. 分析学生数据的班级分布
    print("\n2. 分析学生数据的班级分布...")
    response = session.get(f"{BASE_URL}/api/v1/students/?page_size=100")
    if response.status_code == 200:
        students_data = response.json()
        
        # 统计班级分布
        class_distribution = {}
        grade_distribution = {}
        
        for student in students_data.get('items', []):
            class_name = student.get('className', '未知')
            grade = student.get('grade', '未知')
            
            # 班级分布
            if class_name not in class_distribution:
                class_distribution[class_name] = 0
            class_distribution[class_name] += 1
            
            # 年级分布
            if grade not in grade_distribution:
                grade_distribution[grade] = 0
            grade_distribution[grade] += 1
        
        print("   班级分布:")
        for class_name, count in sorted(class_distribution.items()):
            print(f"     {class_name}: {count}个学生")
        
        print("\n   年级分布:")
        for grade, count in sorted(grade_distribution.items()):
            print(f"     {grade}: {count}个学生")
    
    # 3. 分析班级表数据
    print("\n3. 分析班级表数据...")
    response = session.get(f"{BASE_URL}/api/v1/classes/")
    if response.status_code == 200:
        classes_data = response.json()
        
        print("   班级表中的班级:")
        for cls in classes_data.get('items', []):
            print(f"     ID: {cls.get('id')}, 年级: {cls.get('grade')}, 班级: {cls.get('className')}")
    
    # 4. 建议的解决方案
    print("\n4. 问题分析:")
    print("   - 学生数据中的班级名称: '主校区1班' (通过班级编码生成)")
    print("   - 班级表中的班级名称: '一年级1班', '二年级1班' (直接存储)")
    print("   - 这导致班级选择框中出现两套不同的命名规则")
    
    print("\n5. 建议的解决方案:")
    print("   方案1: 统一使用班级表中的班级名称")
    print("   方案2: 建立学生与班级表的正确关联关系")
    print("   方案3: 修改班级选择逻辑，优先使用班级表数据")
    
    return True

if __name__ == "__main__":
    debug_class_relationship()