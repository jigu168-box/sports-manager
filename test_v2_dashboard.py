#!/usr/bin/env python3
"""
测试V2仪表板功能
"""

import requests
import json

def test_v2_dashboard_apis():
    """测试V2仪表板需要的API"""
    print("🔧 测试V2仪表板API...")
    
    # 1. 登录获取token
    print("\n1️⃣ 登录获取token...")
    login_url = "http://localhost:8001/api/v2/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(login_url, json=login_data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            token = result['access_token']
            print(f"✅ 登录成功! Token: {token[:30]}...")
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 登录请求失败: {e}")
        return False
    
    # 2. 测试学生列表API
    print("\n2️⃣ 测试学生列表API...")
    students_url = "http://localhost:8001/api/v2/academic/students/"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            students_url,
            headers=headers,
            params={"page": 1, "page_size": 1},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 学生列表API正常! 总数: {result.get('total', 0)}")
            print(f"📊 响应格式: {list(result.keys())}")
        else:
            print(f"❌ 学生列表API失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 学生列表请求失败: {e}")
    
    # 3. 测试班级列表API
    print("\n3️⃣ 测试班级列表API...")
    classes_url = "http://localhost:8001/api/v2/academic/classes/"
    
    try:
        response = requests.get(
            classes_url,
            headers=headers,
            params={"page": 1, "page_size": 10},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 班级列表API正常! 总数: {result.get('total', 0)}")
            print(f"📊 响应格式: {list(result.keys())}")
        else:
            print(f"❌ 班级列表API失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 班级列表请求失败: {e}")
    
    # 4. 测试当前用户API
    print("\n4️⃣ 测试当前用户API...")
    me_url = "http://localhost:8001/api/v2/auth/me"
    
    try:
        response = requests.get(me_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 当前用户API正常! 用户: {result.get('username')}")
            print(f"📊 用户信息: {result.get('real_name')} ({result.get('role')})")
        else:
            print(f"❌ 当前用户API失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 当前用户请求失败: {e}")
    
    return True

def main():
    """主函数"""
    print("🚀 开始V2仪表板API测试")
    print("=" * 50)
    
    success = test_v2_dashboard_apis()
    
    if success:
        print("\n✅ V2仪表板API测试完成!")
        print("\n🔧 前端测试步骤:")
        print("1. 确保前端服务运行: npm run dev")
        print("2. 访问V2登录页面: http://localhost:5173/login-v2-simple")
        print("3. 使用 admin/admin123 登录")
        print("4. 访问V2仪表板: http://localhost:5173/dashboard-v2")
        print("5. 测试API版本切换功能")
        
        print("\n📊 预期结果:")
        print("- 可以看到学生和班级统计数据")
        print("- 可以切换V1/V2 API版本")
        print("- V2版本显示分页信息")
        print("- 实时显示Redux状态")
    else:
        print("\n❌ V2仪表板API测试失败")
        print("💡 请检查后端服务状态")
    
    print("\n🏁 测试结束")

if __name__ == "__main__":
    main()