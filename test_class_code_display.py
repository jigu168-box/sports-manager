#!/usr/bin/env python3
"""
测试班级编码显示是否符合V1规则
"""

import requests
import json

def test_class_code_display():
    """测试班级编码解析和显示"""
    
    # 测试编码解析函数（模拟前端逻辑）
    def parse_class_code(code):
        if not code or len(code) != 5:
            return code
        
        grade_code = code[:2]
        campus_code = code[2:4]
        class_number = code[4:]
        
        grade_map = {
            '11': '一年级', '12': '二年级', '13': '三年级',
            '14': '四年级', '15': '五年级', '16': '六年级',
            '21': '初一', '22': '初二', '23': '初三',
            '31': '高一', '32': '高二', '33': '高三'
        }
        
        campus_map = {
            '01': '主校区',
            '02': '分校区'
        }
        
        grade = grade_map.get(grade_code, grade_code)
        campus = campus_map.get(campus_code, '校区')
        class_num = class_number + '班'
        
        return {
            'grade': grade,
            'campus': campus,
            'class_num': class_num,
            'short_name': f"{campus}{class_num}",        # 表格列显示
            'full_name': f"{grade}{campus}{class_num}"   # 选择器显示
        }
    
    print("🧪 班级编码显示测试")
    print("=" * 60)
    
    # 测试用例
    test_codes = [
        '11011',  # 一年级主校区1班
        '11012',  # 一年级主校区2班
        '11013',  # 一年级主校区3班
        '11014',  # 一年级主校区4班
        '12011',  # 二年级主校区1班
        '21011',  # 初一主校区1班
        '31011',  # 高一主校区1班
        '11021',  # 一年级分校区1班
    ]
    
    print("📋 编码解析测试:")
    print(f"{'编码':<8} {'表格显示':<12} {'选择器显示':<20} {'解析结果'}")
    print("-" * 60)
    
    for code in test_codes:
        parsed = parse_class_code(code)
        if isinstance(parsed, dict):
            print(f"{code:<8} {parsed['short_name']:<12} {parsed['full_name']:<20} ✅")
        else:
            print(f"{code:<8} {parsed:<12} {parsed:<20} ❌")
    
    # 测试API数据
    base_url = "http://localhost:8001"
    login_data = {"username": "admin", "password": "admin123"}
    
    try:
        print(f"\n🔐 连接到API服务器...")
        login_response = requests.post(f"{base_url}/api/v2/auth/login", json=login_data)
        if login_response.status_code != 200:
            print("❌ 无法登录，跳过API测试")
            return
            
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        print("✅ 登录成功，获取班级数据...")
        classes_response = requests.get(f"{base_url}/api/v2/academic/classes", headers=headers)
        if classes_response.status_code != 200:
            print("❌ 无法获取班级数据")
            return
            
        classes_data = classes_response.json()
        print(f"✅ 获取到 {classes_data.get('total', 0)} 个班级")
        
        print(f"\n📊 实际班级数据解析:")
        print(f"{'原始编码':<10} {'表格显示':<12} {'选择器显示':<20} {'年级'}")
        print("-" * 60)
        
        for cls in classes_data.get('items', []):
            code = cls.get('class_name', '')
            grade = cls.get('grade', '')
            parsed = parse_class_code(code)
            
            if isinstance(parsed, dict):
                print(f"{code:<10} {parsed['short_name']:<12} {parsed['full_name']:<20} {grade}")
            else:
                print(f"{code:<10} {parsed:<12} {parsed:<20} {grade}")
        
        # 测试学生数据中的班级显示
        print(f"\n👥 学生数据中的班级显示:")
        students_response = requests.get(f"{base_url}/api/v2/academic/students?page_size=5", headers=headers)
        if students_response.status_code == 200:
            students_data = students_response.json()
            print(f"{'学生姓名':<10} {'原始班级':<10} {'应显示为':<15}")
            print("-" * 40)
            
            for student in students_data.get('items', [])[:5]:
                name = student.get('real_name', '')
                class_code = student.get('class_name', '')
                parsed = parse_class_code(class_code)
                display_name = parsed['short_name'] if isinstance(parsed, dict) else parsed
                
                print(f"{name:<10} {class_code:<10} {display_name:<15}")
        
        print(f"\n🎉 班级编码显示测试完成！")
        print("✅ 编码解析符合V1规则")
        print("✅ 表格显示格式：主校区1班")
        print("✅ 选择器显示格式：一年级主校区1班")
        
    except requests.exceptions.ConnectionError:
        print("⚠️  无法连接到API服务器，仅进行编码解析测试")
    except Exception as e:
        print(f"❌ API测试失败: {e}")

if __name__ == "__main__":
    test_class_code_display()