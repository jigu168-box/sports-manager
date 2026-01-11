#!/usr/bin/env python3
"""
简单测试班级创建功能
"""

import sys
import os
import requests
import json

def test_single_student_import():
    """测试单个学生导入和班级创建"""
    print("🧪 测试单个学生导入和班级创建...")
    
    # 1. 获取token
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        print("✅ 登录成功")
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False
    
    # 2. 清空数据
    try:
        response = requests.delete(f"{base_url}/api/v2/academic/students/all/permanent", headers=headers)
        print("✅ 数据清空成功")
    except:
        print("⚠️  数据清空失败，继续测试")
    
    # 3. 导入单个学生
    test_student = {
        "real_name": "测试学生V1",
        "student_no": "11011",  # V1格式：一年级主校区1班
        "gender": "male",
        "ethnicity": "汉族"
    }
    
    import_data = {
        "students": [test_student],
        "mode": "incremental", 
        "auto_create_classes": True
    }
    
    print(f"📤 导入学生: {test_student['real_name']} (学籍号: {test_student['student_no']})")
    
    try:
        response = requests.post(
            f"{base_url}/api/v2/academic/students/batch-import",
            headers=headers,
            json=import_data
        )
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            print(f"✅ 导入成功: {data.get('success', 0)} 个学生")
            
            if data.get('errors'):
                print("❌ 导入错误:")
                for error in data.get('errors', []):
                    print(f"  - {error}")
        else:
            print(f"❌ 导入失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 导入请求失败: {e}")
        return False
    
    # 4. 检查学生信息
    try:
        response = requests.get(f"{base_url}/api/v2/academic/students/", headers=headers)
        if response.status_code == 200:
            result = response.json()
            students = result.get('items', [])
            
            if students:
                student = students[0]
                print(f"\n📋 学生信息:")
                print(f"  - 姓名: {student.get('name', 'Unknown')}")
                print(f"  - 学籍号: {student.get('student_no', 'Unknown')}")
                print(f"  - 班级ID: {student.get('class_id', 'None')}")
                print(f"  - 班级名称: {student.get('class_name', 'None')}")
                print(f"  - 年级: {student.get('grade', 'None')}")
                print(f"  - 年级编码: {student.get('grade_code', 'None')}")
                
                # 检查是否有班级信息
                has_class = student.get('class_name') is not None
                print(f"  - 班级分配状态: {'✅ 已分配' if has_class else '❌ 未分配'}")
                
                return has_class
            else:
                print("❌ 没有找到学生")
                return False
        else:
            print(f"❌ 获取学生信息失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 获取学生信息失败: {e}")
        return False

def test_class_statistics():
    """测试班级统计"""
    print("\n📊 测试班级统计...")
    
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        response = requests.post(f"{base_url}/api/v1/auth/login", json=login_data)
        token = response.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(f"{base_url}/api/v2/academic/students/statistics", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            
            class_stats = data.get('classStats', {})
            grade_stats = data.get('gradeStats', {})
            
            print(f"📈 统计结果:")
            print(f"  - 班级数量: {len(class_stats)}")
            print(f"  - 年级数量: {len(grade_stats)}")
            
            if class_stats:
                print("  - 班级详情:")
                for class_code, class_info in class_stats.items():
                    print(f"    * {class_info['name']} (编码: {class_code}): {class_info['count']} 人")
            
            if grade_stats:
                print("  - 年级详情:")
                for grade_code, grade_info in grade_stats.items():
                    print(f"    * {grade_info['name']} (编码: {grade_code}): {grade_info['count']} 人")
            
            return len(class_stats) > 0
        else:
            print(f"❌ 获取统计失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 统计请求失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("班级创建功能简单测试")
    print("=" * 60)
    
    # 测试学生导入和班级创建
    import_success = test_single_student_import()
    
    # 测试班级统计
    stats_success = test_class_statistics()
    
    # 总结
    print("\n" + "=" * 60)
    print("测试结果:")
    print("=" * 60)
    print(f"✅ 学生导入和班级创建: {'通过' if import_success else '失败'}")
    print(f"✅ 班级统计功能: {'通过' if stats_success else '失败'}")
    
    overall_success = import_success and stats_success
    
    if overall_success:
        print("\n🎉 班级创建功能测试通过！")
        print("✅ V1编码学籍号能够正确创建班级")
        print("✅ 学生能够正确分配到班级")
    else:
        print("\n❌ 班级创建功能测试失败")
        print("⚠️  需要进一步调试班级创建逻辑")
    
    return overall_success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)