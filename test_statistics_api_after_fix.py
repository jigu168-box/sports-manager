#!/usr/bin/env python3
"""
测试修复后的统计API功能
验证多选过滤器和统计信息是否正常工作
"""

import requests
import json

def test_statistics_api():
    """测试统计API"""
    
    print("=" * 80)
    print("测试修复后的统计API功能")
    print("=" * 80)
    
    base_url = "http://localhost:8001/api/v2/academic/students"
    
    try:
        # 测试统计API
        print("\n【测试统计API】")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/statistics")
        if response.status_code == 200:
            stats = response.json()
            print("✅ 统计API调用成功")
            
            if stats.get('success'):
                data = stats['data']
                
                print(f"学生总数: {data['total']}")
                print(f"年级数量: {len(data['gradeStats'])}")
                print(f"班级数量: {len(data['classStats'])}")
                
                print("\n年级统计:")
                for grade_code, grade_info in data['gradeStats'].items():
                    print(f"  年级 {grade_code}: {grade_info['count']}人 ({grade_info['name']})")
                
                print("\n班级统计 (前10个):")
                class_items = list(data['classStats'].items())[:10]
                for class_code, class_info in class_items:
                    print(f"  {class_code}: {class_info['count']}人 ({class_info['name']})")
                
                print(f"\n性别统计: {data['genderStats']}")
                print(f"状态统计: {data['statusStats']}")
                print(f"未分配学生: {data['unassignedCount']}")
                
                # 验证数据完整性
                expected_grades = 6
                expected_classes = 24
                expected_total = 816
                
                if len(data['gradeStats']) == expected_grades:
                    print("✅ 年级数量正确")
                else:
                    print(f"❌ 年级数量错误: 实际{len(data['gradeStats'])}, 预期{expected_grades}")
                
                if len(data['classStats']) == expected_classes:
                    print("✅ 班级数量正确")
                else:
                    print(f"❌ 班级数量错误: 实际{len(data['classStats'])}, 预期{expected_classes}")
                
                if data['total'] == expected_total:
                    print("✅ 学生总数正确")
                else:
                    print(f"❌ 学生总数错误: 实际{data['total']}, 预期{expected_total}")
                
            else:
                print("❌ 统计API返回失败")
                print(f"错误信息: {stats}")
        else:
            print(f"❌ 统计API调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务，请确保后端正在运行")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    try:
        # 测试学生列表API
        print("\n【测试学生列表API】")
        print("-" * 40)
        
        response = requests.get(f"{base_url}?page=1&page_size=10")
        if response.status_code == 200:
            data = response.json()
            print("✅ 学生列表API调用成功")
            
            print(f"总数: {data['total']}")
            print(f"当前页: {data['page']}")
            print(f"页大小: {data['page_size']}")
            print(f"总页数: {data['total_pages']}")
            print(f"返回记录数: {len(data['items'])}")
            
            if data['items']:
                print("\n前3个学生信息:")
                for i, student in enumerate(data['items'][:3]):
                    print(f"  学生{i+1}: {student['real_name']} - 年级{student['grade_code']} - 班级{student['class_code']}")
        else:
            print(f"❌ 学生列表API调用失败: {response.status_code}")
    
    except Exception as e:
        print(f"❌ 学生列表API测试失败: {e}")
    
    try:
        # 测试过滤功能
        print("\n【测试过滤功能】")
        print("-" * 40)
        
        # 测试年级过滤
        response = requests.get(f"{base_url}?grade=11&page_size=5")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 年级11过滤成功: 找到{data['total']}个学生")
            
            # 验证所有返回的学生都是年级11
            all_grade_11 = all(student['grade_code'] == '11' for student in data['items'])
            if all_grade_11:
                print("✅ 年级过滤结果正确")
            else:
                print("❌ 年级过滤结果错误")
        
        # 测试班级过滤 - 使用class_id而不是class_code
        # 首先获取班级11011的ID
        classes_response = requests.get("http://localhost:8001/api/v2/academic/classes?page_size=100")
        if classes_response.status_code == 200:
            classes_data = classes_response.json()
            class_11011 = None
            for cls in classes_data.get('items', []):
                if cls.get('class_code') == '11011':
                    class_11011 = cls
                    break
            
            if class_11011:
                response = requests.get(f"{base_url}?class_id={class_11011['id']}&page_size=5")
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ 班级11011过滤成功: 找到{data['total']}个学生")
                    
                    # 验证所有返回的学生都是班级11011
                    all_class_11011 = all(student['class_code'] == '11011' for student in data['items'])
                    if all_class_11011:
                        print("✅ 班级过滤结果正确")
                    else:
                        print("❌ 班级过滤结果错误")
                else:
                    print(f"❌ 班级过滤API调用失败: {response.status_code}")
            else:
                print("❌ 未找到班级11011")
        else:
            print("❌ 无法获取班级列表")
    
    except Exception as e:
        print(f"❌ 过滤功能测试失败: {e}")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)
    
    return True

if __name__ == "__main__":
    test_statistics_api()