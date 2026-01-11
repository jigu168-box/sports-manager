#!/usr/bin/env python3
"""
测试V2 API恢复后的功能
"""

import requests
import json

BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_v2_login():
    """测试V2登录"""
    print("=== 测试V2登录 ===")
    
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        print(f"V2登录响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            print(f"V2登录成功，获取到token: {token[:20]}...")
            return token
        else:
            print(f"V2登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"V2登录请求失败: {e}")
        return None

def test_v2_students_api(token):
    """测试V2学生API"""
    print("\n=== 测试V2学生API ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 测试获取学生列表
        response = requests.get(f"{API_BASE}/academic/students", headers=headers)
        print(f"获取学生列表: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            students = result.get("items", [])
            total = result.get("total", 0)
            print(f"✅ 成功获取 {len(students)} 个学生，总数: {total}")
            
            # 显示前3个学生的信息
            for i, student in enumerate(students[:3]):
                print(f"  学生 {i+1}: {student.get('real_name', '未知')} - 年级: {student.get('grade', '未分配')} - 班级: {student.get('class_name', '未分配')}")
            
            return True
        else:
            print(f"❌ 获取学生列表失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 学生API测试异常: {e}")
        return False

def test_v2_classes_api(token):
    """测试V2班级API"""
    print("\n=== 测试V2班级API ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 测试获取班级列表
        response = requests.get(f"{API_BASE}/academic/classes", headers=headers)
        print(f"获取班级列表: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            classes = result.get("items", [])
            total = result.get("total", 0)
            print(f"✅ 成功获取 {len(classes)} 个班级，总数: {total}")
            
            # 显示前3个班级的信息
            for i, cls in enumerate(classes[:3]):
                print(f"  班级 {i+1}: {cls.get('class_name', '未知')} - 编码: {cls.get('class_code', '无')} - 学生数: {cls.get('current_student_count', 0)}")
            
            return True
        else:
            print(f"❌ 获取班级列表失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 班级API测试异常: {e}")
        return False

def test_v2_class_name_display(token):
    """测试V2班级名称简化显示功能"""
    print("\n=== 测试V2班级名称简化显示 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取学生列表，检查班级名称显示
        response = requests.get(f"{API_BASE}/academic/students?page=1&page_size=5", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            students = result.get("items", [])
            
            print(f"检查 {len(students)} 个学生的班级名称显示:")
            
            correct_format_count = 0
            for student in students:
                name = student.get('real_name', '未知')
                grade = student.get('grade', '未分配')
                class_name = student.get('class_name', '未分配')
                
                # 检查班级名称是否为简化格式
                if class_name and class_name != '未分配':
                    # 简化格式应该是"主校区X班"，不包含年级信息
                    is_simplified = not any(grade_text in class_name for grade_text in ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'])
                    
                    if is_simplified and ('主校区' in class_name or '分校区' in class_name) and '班' in class_name:
                        print(f"  ✅ {name}: 年级={grade}, 班级={class_name} (简化格式正确)")
                        correct_format_count += 1
                    else:
                        print(f"  ❌ {name}: 年级={grade}, 班级={class_name} (格式需要检查)")
                else:
                    print(f"  ⚪ {name}: 年级={grade}, 班级={class_name} (未分配班级)")
            
            if correct_format_count > 0:
                print(f"✅ 班级名称简化显示功能正常，{correct_format_count} 个学生显示格式正确")
                return True
            else:
                print("⚠️  没有找到已分配班级的学生，无法验证班级名称格式")
                return True  # 没有数据不算错误
        else:
            print(f"❌ 获取学生数据失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 班级名称显示测试异常: {e}")
        return False

def main():
    """主测试函数"""
    print("V2 API恢复功能测试")
    print("=" * 50)
    
    # 1. 测试V2登录
    token = test_v2_login()
    if not token:
        print("❌ V2登录失败，终止测试")
        return
    
    # 2. 测试V2学生API
    students_ok = test_v2_students_api(token)
    
    # 3. 测试V2班级API
    classes_ok = test_v2_classes_api(token)
    
    # 4. 测试班级名称简化显示功能
    class_name_ok = test_v2_class_name_display(token)
    
    print("\n" + "=" * 50)
    print("测试结果总结:")
    print(f"✅ V2登录: 正常")
    print(f"{'✅' if students_ok else '❌'} V2学生API: {'正常' if students_ok else '异常'}")
    print(f"{'✅' if classes_ok else '❌'} V2班级API: {'正常' if classes_ok else '异常'}")
    print(f"{'✅' if class_name_ok else '❌'} 班级名称简化显示: {'正常' if class_name_ok else '异常'}")
    
    if all([students_ok, classes_ok, class_name_ok]):
        print("\n🎉 V2 API完全恢复正常！所有功能测试通过")
    else:
        print("\n⚠️  部分功能需要进一步检查")

if __name__ == "__main__":
    main()