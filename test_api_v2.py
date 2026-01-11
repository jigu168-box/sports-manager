#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API v2 测试脚本
测试新的路由分类结构
"""

import requests
import json
import time

# API基础URL
BASE_URL = "http://localhost:8001"
API_V2_URL = f"{BASE_URL}/api/v2"

class APIv2Tester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        
    def test_v2_info(self):
        """测试v2版本信息"""
        print("\n=== 测试 API v2 版本信息 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"版本: {data.get('version')}")
                print(f"消息: {data.get('message')}")
                print("可用模块:")
                for module, desc in data.get('modules', {}).items():
                    print(f"  - {module}: {desc}")
                return True
            else:
                print(f"错误: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_auth_login(self, username="admin", password="admin123"):
        """测试v2认证登录"""
        print(f"\n=== 测试 v2 认证登录 ===")
        try:
            response = self.session.post(
                f"{API_V2_URL}/auth/login",
                json={"username": username, "password": password}
            )
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token")
                print(f"登录成功，用户: {data.get('user_info', {}).get('username')}")
                print(f"角色: {data.get('user_info', {}).get('role')}")
                
                # 设置认证头
                self.session.headers.update({
                    "Authorization": f"Bearer {self.token}"
                })
                return True
            else:
                print(f"登录失败: {response.text}")
                return False
        except Exception as e:
            print(f"登录请求失败: {str(e)}")
            return False
    
    def test_auth_me(self):
        """测试获取当前用户信息"""
        print(f"\n=== 测试 v2 获取当前用户信息 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/auth/me")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"用户ID: {data.get('id')}")
                print(f"用户名: {data.get('username')}")
                print(f"真实姓名: {data.get('real_name')}")
                print(f"角色: {data.get('role')}")
                return True
            else:
                print(f"获取用户信息失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_admin_users_list(self):
        """测试管理员获取用户列表"""
        print(f"\n=== 测试 v2 管理员获取用户列表 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/admin/users/")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"总用户数: {data.get('total')}")
                print(f"当前页: {data.get('page')}")
                print(f"每页数量: {data.get('page_size')}")
                users = data.get('items', [])
                print(f"返回用户数: {len(users)}")
                for user in users[:3]:  # 只显示前3个用户
                    print(f"  - {user.get('username')} ({user.get('role')})")
                return True
            else:
                print(f"获取用户列表失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_admin_system_info(self):
        """测试管理员获取系统信息"""
        print(f"\n=== 测试 v2 管理员获取系统信息 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/admin/system/info")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"应用名称: {data.get('app_name')}")
                print(f"版本: {data.get('version')}")
                print(f"环境: {data.get('environment')}")
                print(f"调试模式: {data.get('debug')}")
                return True
            else:
                print(f"获取系统信息失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_academic_students_list(self):
        """测试学术模块获取学生列表"""
        print(f"\n=== 测试 v2 学术模块获取学生列表 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/academic/students/")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"总学生数: {data.get('total')}")
                print(f"当前页: {data.get('page')}")
                students = data.get('items', [])
                print(f"返回学生数: {len(students)}")
                return True
            else:
                print(f"获取学生列表失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_academic_classes_list(self):
        """测试学术模块获取班级列表"""
        print(f"\n=== 测试 v2 学术模块获取班级列表 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/academic/classes/")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"总班级数: {data.get('total')}")
                print(f"当前页: {data.get('page')}")
                classes = data.get('items', [])
                print(f"返回班级数: {len(classes)}")
                return True
            else:
                print(f"获取班级列表失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_sports_tests_list(self):
        """测试体育模块获取体测列表"""
        print(f"\n=== 测试 v2 体育模块获取体测列表 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/sports/tests/")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"总体测记录数: {data.get('total')}")
                print(f"当前页: {data.get('page')}")
                return True
            else:
                print(f"获取体测列表失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_sports_standards(self):
        """测试体育模块获取国家标准"""
        print(f"\n=== 测试 v2 体育模块获取国家标准 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/sports/tests/standards/national?grade=7&gender=male")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"年级: {data.get('grade')}")
                print(f"性别: {data.get('gender')}")
                print("标准项目:")
                standards = data.get('standards', {})
                for item, values in standards.items():
                    print(f"  - {item}: 优秀({values.get('excellent')}), 良好({values.get('good')}), 及格({values.get('pass')})")
                return True
            else:
                print(f"获取国家标准失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        print("开始 API v2 测试...")
        print("=" * 50)
        
        results = []
        
        # 基础测试
        results.append(("v2版本信息", self.test_v2_info()))
        
        # 认证测试
        results.append(("认证登录", self.test_auth_login()))
        if self.token:
            results.append(("获取当前用户", self.test_auth_me()))
            
            # 管理员功能测试
            results.append(("管理员-用户列表", self.test_admin_users_list()))
            results.append(("管理员-系统信息", self.test_admin_system_info()))
            
            # 学术模块测试
            results.append(("学术-学生列表", self.test_academic_students_list()))
            results.append(("学术-班级列表", self.test_academic_classes_list()))
            
            # 体育模块测试
            results.append(("体育-体测列表", self.test_sports_tests_list()))
            results.append(("体育-国家标准", self.test_sports_standards()))
        
        # 输出测试结果
        print("\n" + "=" * 50)
        print("测试结果汇总:")
        print("=" * 50)
        
        passed = 0
        failed = 0
        
        for test_name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name:<20} {status}")
            if result:
                passed += 1
            else:
                failed += 1
        
        print(f"\n总计: {len(results)} 个测试")
        print(f"通过: {passed} 个")
        print(f"失败: {failed} 个")
        print(f"成功率: {(passed/len(results)*100):.1f}%")
        
        return failed == 0

def main():
    """主函数"""
    print("体育教学辅助系统 API v2 测试工具")
    print("=" * 50)
    
    tester = APIv2Tester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 所有测试通过！API v2 工作正常。")
    else:
        print("\n⚠️  部分测试失败，请检查API服务状态。")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())