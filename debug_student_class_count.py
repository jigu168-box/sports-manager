#!/usr/bin/env python3
"""
调试学生-班级关联数据，找出人数统计不准确的原因
"""

import requests
import json

BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """测试登录获取token"""
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        return None
    except Exception as e:
        print(f"登录失败: {e}")
        return None

def debug_student_class_relations(token):
    """调试学生-班级关联数据"""
    print("=== 调试学生-班级关联数据 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取所有学生数据
        students_response = requests.get(f"{API_BASE}/academic/students?page_size=100", headers=headers)
        
        if students_response.status_code == 200:
            students_result = students_response.json()
            students = students_result.get("items", [])
            
            print(f"总学生数: {len(students)}")
            
            # 统计班级分布
            class_distribution = {}
            students_with_class = 0
            students_without_class = 0
            
            for student in students:
                class_id = student.get('class_id')
                class_name = student.get('class_name')
                
                if class_id:
                    students_with_class += 1
                    if class_id not in class_distribution:
                        class_distribution[class_id] = {
                            'count': 0,
                            'class_name': class_name or '未知班级',
                            'students': []
                        }
                    class_distribution[class_id]['count'] += 1
                    class_distribution[class_id]['students'].append({
                        'name': student.get('real_name', '未知'),
                        'id': student.get('id')
                    })
                else:
                    students_without_class += 1
            
            print(f"已分配班级的学生: {students_with_class}")
            print(f"未分配班级的学生: {students_without_class}")
            
            print("\n班级学生分布:")
            for class_id, info in class_distribution.items():
                print(f"班级ID {class_id} ({info['class_name']}): {info['count']} 人")
                # 显示前3个学生
                for i, student in enumerate(info['students'][:3]):
                    print(f"  - {student['name']} (ID: {student['id']})")
                if len(info['students']) > 3:
                    print(f"  ... 还有 {len(info['students']) - 3} 个学生")
            
            return class_distribution
        else:
            print(f"获取学生数据失败: {students_response.text}")
            return {}
            
    except Exception as e:
        print(f"调试学生-班级关联异常: {e}")
        return {}

def debug_class_api_calculation(token):
    """调试班级API的学生数量计算"""
    print("\n=== 调试班级API学生数量计算 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取班级数据
        classes_response = requests.get(f"{API_BASE}/academic/classes", headers=headers)
        
        if classes_response.status_code == 200:
            classes_result = classes_response.json()
            classes = classes_result.get("items", [])
            
            print("班级API返回的学生数量:")
            for cls in classes:
                class_id = cls.get('id')
                class_name = cls.get('class_name')
                student_count = cls.get('student_count', 0)
                current_student_count = cls.get('current_student_count', 0)
                
                print(f"班级 {class_name} (ID: {class_id}):")
                print(f"  student_count (实时计算): {student_count}")
                print(f"  current_student_count (存储字段): {current_student_count}")
        else:
            print(f"获取班级数据失败: {classes_response.text}")
            
    except Exception as e:
        print(f"调试班级API异常: {e}")

def check_database_relations():
    """检查数据库中的学生-班级关联表"""
    print("\n=== 检查数据库关联表 ===")
    
    # 这里我们需要直接查询数据库，但由于没有直接数据库访问，
    # 我们通过API的行为来推断问题
    print("通过API行为分析:")
    print("1. 学生API返回的class_id大多为None或空")
    print("2. 班级API计算的student_count数量很大但不准确")
    print("3. 可能的原因:")
    print("   - StudentClassRelation表中的is_current字段值不正确")
    print("   - 学生-班级关联数据不完整或损坏")
    print("   - 查询条件使用了错误的布尔值比较")

def main():
    """主函数"""
    print("学生-班级关联数据调试工具")
    print("=" * 50)
    
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌")
        return
    
    # 调试学生-班级关联
    class_distribution = debug_student_class_relations(token)
    
    # 调试班级API计算
    debug_class_api_calculation(token)
    
    # 检查数据库关联
    check_database_relations()
    
    print("\n" + "=" * 50)
    print("调试结论:")
    
    if not class_distribution:
        print("❌ 大部分学生没有正确的班级关联")
        print("💡 建议：检查StudentClassRelation表的数据完整性")
    else:
        total_assigned = sum(info['count'] for info in class_distribution.values())
        print(f"✅ 发现 {len(class_distribution)} 个班级有学生分配")
        print(f"✅ 总计 {total_assigned} 个学生已正确分配班级")
        
    print("\n修复建议:")
    print("1. 检查StudentClassRelation表中is_current字段的值")
    print("2. 确保查询条件使用正确的布尔值比较（SQLite中True=1）")
    print("3. 重新同步学生-班级关联数据")

if __name__ == "__main__":
    main()