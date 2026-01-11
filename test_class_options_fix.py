#!/usr/bin/env python3
"""
测试班级选项修复效果
"""

import requests
import json
import time

BASE_URL = "http://localhost:8001"

def test_class_options_fix():
    """测试班级选项修复"""
    session = requests.Session()
    
    print("🧪 测试班级选项修复效果")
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
    
    # 2. 获取当前班级数据
    print("\n2. 获取班级表数据...")
    response = session.get(f"{BASE_URL}/api/v1/classes/")
    if response.status_code == 200:
        classes_data = response.json()
        print(f"   班级表中的班级数量: {len(classes_data.get('items', []))}")
        
        for cls in classes_data.get('items', []):
            print(f"     - {cls.get('grade', '未知年级')} {cls.get('className', '未知班级')}")
    else:
        print(f"❌ 获取班级数据失败: {response.status_code}")
    
    # 3. 获取学生数据中的班级分布
    print("\n3. 获取学生数据中的班级分布...")
    response = session.get(f"{BASE_URL}/api/v1/students/?page_size=50")
    if response.status_code == 200:
        students_data = response.json()
        
        class_count = {}
        for student in students_data.get('items', []):
            class_name = student.get('className', '未知')
            grade = student.get('grade', '未知')
            key = f"{grade}-{class_name}"
            
            if key not in class_count:
                class_count[key] = 0
            class_count[key] += 1
        
        print("   学生数据中的班级分布:")
        for class_key, count in sorted(class_count.items()):
            print(f"     - {class_key}: {count}个学生")
    
    # 4. 模拟前端班级选项生成逻辑
    print("\n4. 模拟前端班级选项生成...")
    
    # 获取班级表数据
    classes = classes_data.get('items', []) if 'classes_data' in locals() else []
    
    # 获取学生数据
    students = students_data.get('items', []) if 'students_data' in locals() else []
    
    # 模拟前端逻辑
    class_options = {}
    
    # 优先添加班级表中的正式班级
    for cls in classes:
        if cls.get('className') and cls.get('grade'):
            class_name = cls['className']
            class_options[class_name] = {
                'value': class_name,
                'label': class_name,
                'grade': cls['grade'],
                'isOfficial': True
            }
    
    # 添加学生数据中的班级
    student_classes = set()
    for student in students:
        if student.get('className') and student.get('grade'):
            student_classes.add(f"{student['grade']}-{student['className']}")
    
    for class_key in student_classes:
        grade, class_name = class_key.split('-', 1)
        
        # 智能匹配：检查是否已经有对应的正式班级
        def extract_class_number(name):
            import re
            match = re.search(r'(\d+)班$', name)
            return match.group(1) if match else None
        
        has_matching_official = False
        for option in class_options.values():
            if option['isOfficial'] and option['grade'] == grade:
                official_num = extract_class_number(option['value'])
                student_num = extract_class_number(class_name)
                
                if official_num and student_num and official_num == student_num:
                    has_matching_official = True
                    break
        
        if not has_matching_official and class_name not in class_options:
            class_options[class_name] = {
                'value': class_name,
                'label': f"{class_name} (临时)",
                'grade': grade,
                'isOfficial': False
            }
    
    # 排序并显示结果
    grade_order = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', 
                   '七年级', '八年级', '九年级', '高一', '高二', '高三']
    
    sorted_options = sorted(class_options.values(), key=lambda x: (
        grade_order.index(x['grade']) if x['grade'] in grade_order else 999,
        not x['isOfficial'],  # 正式班级优先
        x['value']
    ))
    
    print("   生成的班级选项:")
    for option in sorted_options:
        status = "正式" if option['isOfficial'] else "临时"
        print(f"     - {option['label']} ({option['grade']}, {status})")
    
    # 5. 验证结果
    print("\n5. 验证结果...")
    official_count = sum(1 for opt in sorted_options if opt['isOfficial'])
    temp_count = sum(1 for opt in sorted_options if not opt['isOfficial'])
    
    print(f"   正式班级数量: {official_count}")
    print(f"   临时班级数量: {temp_count}")
    print(f"   总班级数量: {len(sorted_options)}")
    
    # 检查是否有重复或冲突
    class_names = [opt['value'] for opt in sorted_options]
    if len(class_names) == len(set(class_names)):
        print("   ✅ 没有重复的班级名称")
    else:
        print("   ❌ 存在重复的班级名称")
    
    # 检查是否优先显示正式班级
    if official_count > 0:
        print("   ✅ 包含正式班级数据")
    else:
        print("   ⚠️  没有正式班级数据")
    
    return True

if __name__ == "__main__":
    test_class_options_fix()