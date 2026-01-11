#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试增强版永久删除功能
"""

import requests
import json
import time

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
            token = result.get("access_token")
            print(f"✅ 登录成功，token: {token[:20]}...")
            return token
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 登录请求失败: {str(e)}")
        return None

def check_current_data(headers):
    """检查当前数据状态"""
    print("\n📊 检查当前数据状态...")
    
    try:
        # 检查学生数量
        response = requests.get(f"{API_V2_BASE}/academic/students/", headers=headers)
        if response.status_code == 200:
            data = response.json()
            student_count = data.get('total', 0)
            print(f"   学生总数: {student_count}")
        else:
            print(f"   ❌ 获取学生数据失败: {response.status_code}")
            student_count = -1
        
        # 检查统计信息
        response = requests.get(f"{API_V2_BASE}/academic/students/statistics", headers=headers)
        if response.status_code == 200:
            stats = response.json().get('data', {})
            print(f"   活跃学生: {stats.get('statusStats', {}).get('active', 0)}")
            print(f"   班级数量: {len(stats.get('classStats', {}))}")
            print(f"   年级数量: {len(stats.get('gradeStats', {}))}")
        else:
            print(f"   ⚠️  获取统计信息失败: {response.status_code}")
        
        return student_count
        
    except Exception as e:
        print(f"   ❌ 检查数据失败: {str(e)}")
        return -1

def test_soft_delete(headers):
    """测试软删除功能"""
    print("\n🧹 测试软删除功能...")
    
    try:
        response = requests.delete(f"{API_V2_BASE}/academic/students/", headers=headers)
        
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 软删除成功")
            print(f"消息: {result.get('message', '无消息')}")
            return True
        else:
            print("❌ 软删除失败")
            return False
            
    except Exception as e:
        print(f"❌ 软删除请求失败: {str(e)}")
        return False

def test_permanent_delete(headers):
    """测试永久删除功能"""
    print("\n💀 测试永久删除功能...")
    
    try:
        start_time = time.time()
        
        response = requests.delete(f"{API_V2_BASE}/academic/students/permanent", headers=headers)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️  请求用时: {duration:.2f} 秒")
        print(f"📊 状态码: {response.status_code}")
        print(f"📄 响应: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 永久删除成功")
            print(f"消息: {result.get('message', '无消息')}")
            return True
        elif response.status_code == 422:
            print("❌ 422错误 - 数据验证失败")
            try:
                error_data = response.json()
                print(f"错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
            except:
                pass
            return False
        elif response.status_code == 403:
            print("❌ 403错误 - 权限不足")
            return False
        elif response.status_code == 401:
            print("❌ 401错误 - 认证失败")
            return False
        else:
            print(f"❌ 永久删除失败，状态码: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 永久删除请求失败: {str(e)}")
        return False

def test_user_info(headers):
    """测试用户信息和权限"""
    print("\n👤 检查用户信息和权限...")
    
    try:
        # 尝试获取用户信息（如果有相关端点）
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        if response.status_code == 200:
            user_info = response.json()
            print(f"   用户名: {user_info.get('username', 'unknown')}")
            print(f"   角色: {user_info.get('role', 'unknown')}")
            print(f"   权限: {user_info.get('permissions', [])}")
        else:
            print(f"   ⚠️  无法获取用户信息: {response.status_code}")
    except Exception as e:
        print(f"   ⚠️  用户信息检查失败: {str(e)}")

def main():
    print("🧪 永久删除功能健壮性测试")
    print("=" * 60)
    
    # 1. 获取认证
    token = get_auth_token()
    if not token:
        print("❌ 无法获取token，测试终止")
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 2. 检查用户权限
    test_user_info(headers)
    
    # 3. 检查当前数据
    initial_count = check_current_data(headers)
    
    if initial_count == 0:
        print("\n💡 数据库为空，先添加一些测试数据...")
        # 可以在这里添加一些测试数据
        test_data = {
            "mode": "incremental",
            "students": [
                {
                    "real_name": "测试学生1",
                    "gender": "male",
                    "student_no": "G110101200001011111"
                },
                {
                    "real_name": "测试学生2", 
                    "gender": "female",
                    "student_no": "G110101200002022222"
                }
            ]
        }
        
        try:
            response = requests.post(f"{API_V2_BASE}/academic/students/batch-import", 
                                   headers=headers, json=test_data, timeout=30)
            if response.status_code == 200:
                print("✅ 测试数据添加成功")
                check_current_data(headers)
            else:
                print(f"⚠️  测试数据添加失败: {response.status_code}")
        except Exception as e:
            print(f"⚠️  测试数据添加异常: {str(e)}")
    
    # 4. 测试软删除
    if initial_count > 0:
        soft_success = test_soft_delete(headers)
        if soft_success:
            check_current_data(headers)
    
    # 5. 测试永久删除
    permanent_success = test_permanent_delete(headers)
    
    # 6. 验证最终结果
    if permanent_success:
        print("\n📊 验证永久删除结果...")
        final_count = check_current_data(headers)
        
        if final_count == 0:
            print("🎉 永久删除功能测试成功！数据库已完全清空")
        else:
            print(f"⚠️  永久删除可能不完整，还有 {final_count} 条记录")
    else:
        print("\n❌ 永久删除功能测试失败")
    
    print("\n" + "=" * 60)
    print("测试完成")

if __name__ == "__main__":
    main()