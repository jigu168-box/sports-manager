#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试优化后的批量导入功能 - 支持大数据量
"""

import requests
import json
import time
import random

# API配置
BASE_URL = "http://localhost:8000"
API_V2_BASE = f"{BASE_URL}/api/v2"

def get_auth_token():
    """获取认证token"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            return result.get("access_token")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 登录请求失败: {str(e)}")
        return None

def generate_test_students(count=100):
    """生成测试学生数据"""
    students = []
    
    surnames = ['张', '王', '李', '赵', '刘', '陈', '杨', '黄', '周', '吴']
    given_names = ['伟', '芳', '娜', '敏', '静', '丽', '强', '磊', '军', '洋']
    ethnicities = ['汉族', '满族', '回族', '蒙古族', '朝鲜族']
    
    for i in range(count):
        # 生成随机身份证号
        year = random.randint(2005, 2015)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        region = random.choice(['110101', '110102', '110105', '110108'])
        sequence = f"{random.randint(1, 999):03d}"
        gender_code = random.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])  # 奇数男，偶数女
        
        id_card = f"{region}{year:04d}{month:02d}{day:02d}{sequence}{gender_code}"
        student_no = f"G{id_card}"
        
        student = {
            "real_name": f"{random.choice(surnames)}{random.choice(given_names)}",
            "student_no": student_no,
            "gender": "male" if gender_code % 2 == 1 else "female",
            "ethnicity": random.choice(ethnicities),
            "home_address": f"北京市朝阳区测试街道{i+1}号",
            "birth_date": f"{year}-{month:02d}-{day:02d}"
        }
        students.append(student)
    
    return students

def test_small_batch():
    """测试小批量导入（50个学生）"""
    print("\n🧪 测试小批量导入（50个学生）")
    
    token = get_auth_token()
    if not token:
        return False
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 生成测试数据
    students = generate_test_students(50)
    import_data = {
        "mode": "incremental",
        "auto_create_classes": True,
        "students": students
    }
    
    print(f"📤 开始导入 {len(students)} 个学生...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{API_V2_BASE}/academic/students/batch-import",
            headers=headers,
            json=import_data,
            timeout=120  # 2分钟超时
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️  请求用时: {duration:.2f} 秒")
        print(f"📊 状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 小批量导入成功")
            print(f"📈 导入结果: {result.get('message', '无消息')}")
            return True
        else:
            print(f"❌ 导入失败: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ 请求超时")
        return False
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
        return False

def test_large_batch():
    """测试大批量导入（500个学生）"""
    print("\n🧪 测试大批量导入（500个学生）")
    
    token = get_auth_token()
    if not token:
        return False
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 生成测试数据
    students = generate_test_students(500)
    import_data = {
        "mode": "incremental",
        "auto_create_classes": True,
        "students": students
    }
    
    print(f"📤 开始导入 {len(students)} 个学生...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{API_V2_BASE}/academic/students/batch-import",
            headers=headers,
            json=import_data,
            timeout=300  # 5分钟超时
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️  请求用时: {duration:.2f} 秒")
        print(f"📊 状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 大批量导入成功")
            print(f"📈 导入结果: {result.get('message', '无消息')}")
            
            # 显示详细统计
            data = result.get('data', {})
            print(f"📊 详细统计:")
            print(f"   总数: {data.get('total', 0)}")
            print(f"   成功: {data.get('success', 0)}")
            print(f"   更新: {data.get('updated', 0)}")
            print(f"   跳过: {data.get('skipped', 0)}")
            print(f"   失败: {len(data.get('errors', []))}")
            print(f"   处理时间: {data.get('processing_time', 0)} 秒")
            
            return True
        else:
            print(f"❌ 导入失败: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ 请求超时（5分钟）")
        return False
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
        return False

def verify_import_results():
    """验证导入结果"""
    print("\n📊 验证导入结果...")
    
    token = get_auth_token()
    if not token:
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{API_V2_BASE}/academic/students/", headers=headers)
        if response.status_code == 200:
            data = response.json()
            total = data.get('total', 0)
            print(f"✅ 当前学生总数: {total}")
            
            # 获取统计信息
            stats_response = requests.get(f"{API_V2_BASE}/academic/students/statistics", headers=headers)
            if stats_response.status_code == 200:
                stats = stats_response.json().get('data', {})
                print(f"📈 统计信息:")
                print(f"   性别分布: 男 {stats.get('genderStats', {}).get('male', 0)}, 女 {stats.get('genderStats', {}).get('female', 0)}")
                print(f"   民族数量: {len(stats.get('ethnicityStats', {}))}")
                print(f"   状态分布: 在学 {stats.get('statusStats', {}).get('active', 0)}")
        else:
            print(f"❌ 获取学生列表失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 验证请求失败: {str(e)}")

def main():
    print("🚀 优化批量导入功能测试")
    print("=" * 60)
    
    # 测试小批量
    small_success = test_small_batch()
    
    if small_success:
        # 测试大批量
        large_success = test_large_batch()
        
        # 验证结果
        verify_import_results()
        
        if large_success:
            print("\n🎉 所有测试通过！批量导入功能优化成功")
        else:
            print("\n⚠️  大批量测试失败，但小批量正常")
    else:
        print("\n❌ 小批量测试失败，请检查后端服务")
    
    print("\n" + "=" * 60)
    print("测试完成")

if __name__ == "__main__":
    main()