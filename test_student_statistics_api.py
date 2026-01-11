#!/usr/bin/env python3
"""
测试学生统计API
"""

import requests
import json

def test_student_statistics_api():
    """测试学生统计API"""
    
    print("=== 测试学生统计API ===")
    
    # API配置
    base_url = "http://localhost:8001"
    
    # 1. 登录
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ 登录成功")
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False
    
    # 2. 测试统计API
    print("\n测试学生统计API...")
    
    try:
        stats_response = requests.get(f"{base_url}/api/v2/academic/students/statistics", headers=headers)
        
        if stats_response.status_code == 200:
            stats_data = stats_response.json()
            print("✅ 统计API调用成功")
            
            if stats_data.get('success'):
                data = stats_data.get('data', {})
                
                print(f"\n统计数据:")
                print(f"  总学生数: {data.get('total', 0)}")
                
                print(f"\n年级分布:")
                grade_stats = data.get('gradeStats', {})
                for grade_code, grade_info in grade_stats.items():
                    print(f"  年级 {grade_code} ({grade_info.get('name', '')}): {grade_info.get('count', 0)} 人")
                
                print(f"\n班级分布:")
                class_stats = data.get('classStats', {})
                for class_code, class_info in class_stats.items():
                    print(f"  班级 {class_code} ({class_info.get('name', '')}): {class_info.get('count', 0)} 人")
                
                print(f"\n性别分布:")
                gender_stats = data.get('genderStats', {})
                for gender, count in gender_stats.items():
                    gender_name = '男' if gender == 'male' else '女'
                    print(f"  {gender_name}: {count} 人")
                
                print(f"\n民族分布 (前5个):")
                ethnicity_stats = data.get('ethnicityStats', {})
                sorted_ethnicities = sorted(ethnicity_stats.items(), key=lambda x: x[1], reverse=True)
                for ethnicity, count in sorted_ethnicities[:5]:
                    print(f"  {ethnicity}: {count} 人")
                
                print(f"\n状态分布:")
                status_stats = data.get('statusStats', {})
                for status, count in status_stats.items():
                    status_name = '在学' if status == 'active' else '离校'
                    print(f"  {status_name}: {count} 人")
                
                unassigned = data.get('unassignedCount', 0)
                print(f"\n未分配班级: {unassigned} 人")
                
                # 验证数据一致性
                total_by_grade = sum(info.get('count', 0) for info in grade_stats.values())
                total_by_class = sum(info.get('count', 0) for info in class_stats.values())
                total_by_gender = sum(gender_stats.values())
                
                print(f"\n数据一致性检查:")
                print(f"  总数: {data.get('total', 0)}")
                print(f"  按年级统计总数: {total_by_grade}")
                print(f"  按班级统计总数: {total_by_class}")
                print(f"  按性别统计总数: {total_by_gender}")
                print(f"  未分配学生: {unassigned}")
                
                if total_by_grade == total_by_class == total_by_gender:
                    print("✅ 数据一致性检查通过")
                else:
                    print("⚠️  数据一致性检查发现差异")
                
            else:
                print(f"❌ API返回失败: {stats_data.get('message', '未知错误')}")
                return False
                
        else:
            print(f"❌ 统计API调用失败: {stats_response.status_code}")
            print(f"   响应: {stats_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_student_statistics_api()