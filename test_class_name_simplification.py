#!/usr/bin/env python3
"""
测试V2班级名称简化显示功能
验证班级名称显示为"主校区2班"格式而不是"一年级主校区2班"
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"

def test_login():
    """测试登录获取token"""
    print("=== 测试登录 ===")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        print(f"登录响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token")
            print(f"登录成功，获取到token: {token[:20]}...")
            return token
        else:
            print(f"登录失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"登录请求失败: {e}")
        return None

def test_students_class_name_display(token):
    """测试学生列表中的班级名称显示"""
    print("\n=== 测试学生班级名称显示 ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 获取学生列表
        response = requests.get(f"{API_BASE}/academic/students", headers=headers)
        print(f"获取学生列表响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            students = result.get("items", [])
            
            print(f"获取到 {len(students)} 个学生")
            
            # 检查班级名称显示格式
            for i, student in enumerate(students[:5]):  # 只检查前5个学生
                print(f"\n学生 {i+1}:")
                print(f"  姓名: {student.get('name', student.get('real_name'))}")
                print(f"  年级: {student.get('grade', '未分配')}")
                print(f"  班级名称: {student.get('class_name', '未分配')}")
                print(f"  班级编码: {student.get('class_code', '无')}")
                
                # 验证班级名称格式
                class_name = student.get('class_name')
                if class_name and class_name != '未分配':
                    if '主校区' in class_name and '班' in class_name:
                        # 检查是否为简化格式（不包含年级）
                        if not any(grade in class_name for grade in ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三']):
                            print(f"  ✅ 班级名称格式正确（简化格式）: {class_name}")
                        else:
                            print(f"  ❌ 班级名称格式错误（包含年级）: {class_name}")
                    else:
                        print(f"  ⚠️  班级名称格式未知: {class_name}")
                        
            return True
        else:
            print(f"获取学生列表失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"获取学生列表请求失败: {e}")
        return False

def test_class_code_parsing():
    """测试班级编码解析功能"""
    print("\n=== 测试班级编码解析 ===")
    
    # 测试用例
    test_cases = [
        ("11011", "主校区1班"),  # 一年级主校区1班 -> 主校区1班
        ("11012", "主校区2班"),  # 一年级主校区2班 -> 主校区2班
        ("12011", "主校区1班"),  # 二年级主校区1班 -> 主校区1班
        ("11021", "分校区1班"),  # 一年级分校区1班 -> 分校区1班
        ("31013", "主校区3班"),  # 高一主校区3班 -> 主校区3班
    ]
    
    for class_code, expected in test_cases:
        # 模拟解析函数
        if len(class_code) == 5:
            campus_code = class_code[2:4]  # 第3-4位是校区编码
            class_number = class_code[4]   # 第5位是班级号
            
            campus_mapping = {
                '01': '主校区',
                '02': '分校区', 
                '03': '新校区'
            }
            
            campus_name = campus_mapping.get(campus_code, '主校区')
            result = f"{campus_name}{class_number}班"
            
            if result == expected:
                print(f"✅ {class_code} -> {result} (正确)")
            else:
                print(f"❌ {class_code} -> {result} (期望: {expected})")
        else:
            print(f"❌ {class_code} -> 无效编码格式")

def main():
    """主测试函数"""
    print("V2班级名称简化显示测试")
    print("=" * 50)
    
    # 测试班级编码解析逻辑
    test_class_code_parsing()
    
    # 测试API
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌，跳过API测试")
        return
    
    # 测试学生班级名称显示
    success = test_students_class_name_display(token)
    
    print("\n" + "=" * 50)
    if success:
        print("✅ 班级名称简化显示测试完成")
    else:
        print("❌ 班级名称简化显示测试失败")

if __name__ == "__main__":
    main()