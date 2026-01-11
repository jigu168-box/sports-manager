#!/usr/bin/env python3
"""
用户管理功能完整测试
测试所有新增的用户管理API端点
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8003"

class UserManagementTester:
    def __init__(self):
        self.session = requests.Session()
        self.access_token = None
        self.test_user_id = None
    
    def test_admin_login(self):
        """测试管理员登录"""
        print("=" * 50)
        print("🔐 测试管理员登录")
        
        try:
            login_data = {
                "username": "admin_user",
                "password": "admin123"
            }
            
            response = self.session.post(
                f"{BASE_URL}/api/v1/auth/login",
                json=login_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                print(f"✅ 管理员登录成功")
                print(f"   令牌: {self.access_token[:20]}...")
                return True
            else:
                print(f"❌ 登录失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 登录异常: {str(e)}")
            return False
    
    def test_create_user(self):
        """测试创建用户"""
        print("\n" + "=" * 50)
        print("👤 测试创建用户")
        
        if not self.access_token:
            print("❌ 需要先登录")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            user_data = {
                "username": f"test_user_{int(datetime.now().timestamp())}",
                "password": "TestPass123!",
                "real_name": "测试用户",
                "email": "test@example.com",
                "phone": "13800138000",
                "role": "teacher"
            }
            
            response = self.session.post(
                f"{BASE_URL}/api/v1/users/",
                json=user_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.test_user_id = data.get("user", {}).get("id")
                print(f"✅ 用户创建成功")
                print(f"   用户ID: {self.test_user_id}")
                print(f"   用户名: {data.get('user', {}).get('username')}")
                return True
            else:
                print(f"❌ 创建用户失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 创建用户异常: {str(e)}")
            return False
    
    def test_get_user_detail(self):
        """测试获取用户详情"""
        print("\n" + "=" * 50)
        print("📋 测试获取用户详情")
        
        if not self.access_token or not self.test_user_id:
            print("❌ 需要先创建用户")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = self.session.get(
                f"{BASE_URL}/api/v1/users/{self.test_user_id}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 获取用户详情成功")
                print(f"   用户名: {data.get('username')}")
                print(f"   姓名: {data.get('real_name')}")
                print(f"   邮箱: {data.get('email')}")
                print(f"   角色: {data.get('role')}")
                print(f"   状态: {data.get('status')}")
                return True
            else:
                print(f"❌ 获取用户详情失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 获取用户详情异常: {str(e)}")
            return False
    
    def test_update_user(self):
        """测试更新用户信息"""
        print("\n" + "=" * 50)
        print("✏️ 测试更新用户信息")
        
        if not self.access_token or not self.test_user_id:
            print("❌ 需要先创建用户")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            update_data = {
                "real_name": "更新后的测试用户",
                "phone": "13900139000"
            }
            
            response = self.session.put(
                f"{BASE_URL}/api/v1/users/{self.test_user_id}",
                json=update_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 用户信息更新成功")
                print(f"   新姓名: {data.get('user', {}).get('real_name')}")
                print(f"   新电话: {data.get('user', {}).get('phone')}")
                return True
            else:
                print(f"❌ 更新用户信息失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 更新用户信息异常: {str(e)}")
            return False
    
    def test_reset_password(self):
        """测试重置密码"""
        print("\n" + "=" * 50)
        print("🔑 测试重置密码")
        
        if not self.access_token or not self.test_user_id:
            print("❌ 需要先创建用户")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = self.session.post(
                f"{BASE_URL}/api/v1/users/{self.test_user_id}/reset-password",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 密码重置成功")
                print(f"   消息: {data.get('message')}")
                if data.get('temporary_password'):
                    print(f"   临时密码: {data.get('temporary_password')}")
                return True
            else:
                print(f"❌ 重置密码失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 重置密码异常: {str(e)}")
            return False
    
    def test_toggle_user_status(self):
        """测试切换用户状态"""
        print("\n" + "=" * 50)
        print("🔄 测试切换用户状态")
        
        if not self.access_token or not self.test_user_id:
            print("❌ 需要先创建用户")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # 禁用用户
            status_data = {"status": "inactive"}
            response = self.session.put(
                f"{BASE_URL}/api/v1/users/{self.test_user_id}/toggle-status",
                json=status_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 用户状态切换成功")
                print(f"   消息: {data.get('message')}")
                
                # 重新启用用户
                status_data = {"status": "active"}
                response = self.session.put(
                    f"{BASE_URL}/api/v1/users/{self.test_user_id}/toggle-status",
                    json=status_data,
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ 用户重新启用成功")
                    print(f"   消息: {data.get('message')}")
                    return True
                
            print(f"❌ 切换用户状态失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
                
        except Exception as e:
            print(f"❌ 切换用户状态异常: {str(e)}")
            return False
    
    def test_change_password(self):
        """测试修改密码"""
        print("\n" + "=" * 50)
        print("🔐 测试修改密码")
        
        if not self.access_token:
            print("❌ 需要先登录")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            password_data = {
                "current_password": "admin123",
                "new_password": "NewAdmin123!"
            }
            
            response = self.session.put(
                f"{BASE_URL}/api/v1/auth/change-password",
                json=password_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 密码修改成功")
                print(f"   消息: {data.get('message')}")
                
                # 改回原密码
                password_data = {
                    "current_password": "NewAdmin123!",
                    "new_password": "Admin123!"  # 符合密码强度要求
                }
                
                response = self.session.put(
                    f"{BASE_URL}/api/v1/auth/change-password",
                    json=password_data,
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"✅ 密码恢复成功")
                    return True
                
            print(f"❌ 修改密码失败: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
                
        except Exception as e:
            print(f"❌ 修改密码异常: {str(e)}")
            return False
    
    def test_delete_user(self):
        """测试删除用户"""
        print("\n" + "=" * 50)
        print("🗑️ 测试删除用户")
        
        if not self.access_token or not self.test_user_id:
            print("❌ 需要先创建用户")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = self.session.delete(
                f"{BASE_URL}/api/v1/users/{self.test_user_id}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 用户删除成功")
                print(f"   消息: {data.get('message')}")
                return True
            else:
                print(f"❌ 删除用户失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 删除用户异常: {str(e)}")
            return False
    
    def test_get_users_list(self):
        """测试获取用户列表"""
        print("\n" + "=" * 50)
        print("📋 测试获取用户列表")
        
        if not self.access_token:
            print("❌ 需要先登录")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = self.session.get(
                f"{BASE_URL}/api/v1/auth/users?page=1&page_size=10",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 获取用户列表成功")
                print(f"   总用户数: {data.get('total')}")
                print(f"   当前页: {data.get('page')}")
                print(f"   页面大小: {data.get('page_size')}")
                
                users = data.get('items', [])
                print(f"   用户列表:")
                for user in users[:3]:  # 只显示前3个用户
                    print(f"     - {user.get('username')} ({user.get('real_name')}) - {user.get('role')}")
                
                return True
            else:
                print(f"❌ 获取用户列表失败: {response.status_code}")
                print(f"   响应: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 获取用户列表异常: {str(e)}")
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始用户管理功能完整测试")
        print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        tests = [
            ("管理员登录", self.test_admin_login),
            ("获取用户列表", self.test_get_users_list),
            ("创建用户", self.test_create_user),
            ("获取用户详情", self.test_get_user_detail),
            ("更新用户信息", self.test_update_user),
            ("重置密码", self.test_reset_password),
            ("切换用户状态", self.test_toggle_user_status),
            ("修改密码", self.test_change_password),
            ("删除用户", self.test_delete_user),
        ]
        
        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"❌ 测试 {test_name} 发生异常: {str(e)}")
                failed += 1
        
        print("\n" + "=" * 60)
        print("📊 测试结果汇总")
        print("=" * 60)
        print(f"✅ 通过: {passed}")
        print(f"❌ 失败: {failed}")
        print(f"📈 成功率: {passed/(passed+failed)*100:.1f}%")
        
        if failed == 0:
            print("🎉 所有用户管理功能测试通过！")
            return True
        else:
            print("⚠️ 部分测试失败，请检查相关功能")
            return False

if __name__ == "__main__":
    tester = UserManagementTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)