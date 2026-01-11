#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API v2 扩展测试脚本
测试更多功能和边界情况
"""

import requests
import json
import time

# API基础URL
BASE_URL = "http://localhost:8001"
API_V2_URL = f"{BASE_URL}/api/v2"

class APIv2ExtendedTester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        
    def login(self, username="admin", password="admin123"):
        """登录获取token"""
        response = self.session.post(
            f"{API_V2_URL}/auth/login",
            json={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
            return True
        return False
    
    def test_auth_refresh(self):
        """测试令牌刷新"""
        print("\n=== 测试令牌刷新 ===")
        try:
            response = self.session.post(f"{API_V2_URL}/auth/refresh")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"新令牌获取成功，用户: {data.get('user_info', {}).get('username')}")
                return True
            else:
                print(f"刷新失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_auth_logout(self):
        """测试登出"""
        print("\n=== 测试登出 ===")
        try:
            response = self.session.post(f"{API_V2_URL}/auth/logout")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"登出成功: {data.get('message')}")
                return True
            else:
                print(f"登出失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_admin_system_health(self):
        """测试系统健康检查"""
        print("\n=== 测试系统健康检查 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/admin/system/health")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"系统状态: {data.get('status')}")
                print(f"数据库: {data.get('database')}")
                disk = data.get('disk_usage', {})
                print(f"磁盘使用率: {disk.get('percent', 0):.1f}%")
                memory = data.get('memory', {})
                print(f"内存使用率: {memory.get('percent', 0):.1f}%")
                return True
            else:
                print(f"健康检查失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_admin_system_statistics(self):
        """测试系统统计"""
        print("\n=== 测试系统统计 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/admin/system/statistics")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                users = data.get('users', {})
                students = data.get('students', {})
                classes = data.get('classes', {})
                print(f"用户总数: {users.get('total', 0)}")
                print(f"学生总数: {students.get('total', 0)}")
                print(f"班级总数: {classes.get('total', 0)}")
                return True
            else:
                print(f"获取统计失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_academic_classes_codes(self):
        """测试班级编码功能"""
        print("\n=== 测试班级编码功能 ===")
        try:
            # 测试生成班级编码
            response = self.session.get(f"{API_V2_URL}/academic/classes/codes/generate?grade_code=21&campus_id=1&class_number=1")
            print(f"生成编码状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                code = data.get('code')
                print(f"生成的班级编码: {code}")
                
                # 测试解析班级编码
                response2 = self.session.get(f"{API_V2_URL}/academic/classes/codes/parse/{code}")
                print(f"解析编码状态码: {response2.status_code}")
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"解析结果: {data2.get('full_name')}")
                    
                    # 测试验证班级编码
                    response3 = self.session.get(f"{API_V2_URL}/academic/classes/codes/validate/{code}")
                    print(f"验证编码状态码: {response3.status_code}")
                    if response3.status_code == 200:
                        data3 = response3.json()
                        print(f"编码有效性: {data3.get('is_valid')}")
                        return True
            
            return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_academic_students_search(self):
        """测试学生搜索功能"""
        print("\n=== 测试学生搜索功能 ===")
        try:
            # 测试搜索学生
            response = self.session.get(f"{API_V2_URL}/academic/students/?search=张&page_size=5")
            print(f"搜索状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"搜索到学生数: {data.get('total', 0)}")
                students = data.get('items', [])
                for student in students[:3]:
                    print(f"  - {student.get('name')} (学号: {student.get('student_no')})")
                return True
            else:
                print(f"搜索失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_sports_statistics(self):
        """测试体育统计功能"""
        print("\n=== 测试体育统计功能 ===")
        try:
            response = self.session.get(f"{API_V2_URL}/sports/tests/statistics/summary")
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"总学生数: {data.get('total_students', 0)}")
                print(f"总测试数: {data.get('total_tests', 0)}")
                print(f"平均分: {data.get('average_score', 0)}")
                print(f"及格率: {data.get('pass_rate', 0)}%")
                return True
            else:
                print(f"获取统计失败: {response.text}")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def test_error_handling(self):
        """测试错误处理"""
        print("\n=== 测试错误处理 ===")
        results = []
        
        # 测试无效的学生ID
        try:
            response = self.session.get(f"{API_V2_URL}/academic/students/99999")
            print(f"无效学生ID状态码: {response.status_code}")
            results.append(response.status_code == 404)
        except:
            results.append(False)
        
        # 测试无效的班级编码
        try:
            response = self.session.get(f"{API_V2_URL}/academic/classes/codes/parse/INVALID")
            print(f"无效班级编码状态码: {response.status_code}")
            results.append(response.status_code == 400)
        except:
            results.append(False)
        
        # 测试无权限访问
        old_headers = self.session.headers.copy()
        self.session.headers.pop('Authorization', None)
        try:
            response = self.session.get(f"{API_V2_URL}/admin/users/")
            print(f"无权限访问状态码: {response.status_code}")
            results.append(response.status_code in [401, 403, 422])  # 接受多种错误码
        except:
            results.append(False)
        finally:
            self.session.headers.update(old_headers)
        
        return all(results)
    
    def test_api_documentation(self):
        """测试API文档访问"""
        print("\n=== 测试API文档访问 ===")
        try:
            response = requests.get(f"{BASE_URL}/docs")
            print(f"API文档状态码: {response.status_code}")
            if response.status_code == 200:
                print("API文档可正常访问")
                return True
            else:
                print("API文档访问失败")
                return False
        except Exception as e:
            print(f"请求失败: {str(e)}")
            return False
    
    def run_extended_tests(self):
        """运行扩展测试"""
        print("开始 API v2 扩展测试...")
        print("=" * 60)
        
        # 先登录
        if not self.login():
            print("❌ 登录失败，无法进行后续测试")
            return False
        
        results = []
        
        # 认证功能测试
        results.append(("令牌刷新", self.test_auth_refresh()))
        results.append(("用户登出", self.test_auth_logout()))
        
        # 重新登录以继续测试
        self.login()
        
        # 管理员功能测试
        results.append(("系统健康检查", self.test_admin_system_health()))
        results.append(("系统统计", self.test_admin_system_statistics()))
        
        # 学术功能测试
        results.append(("班级编码功能", self.test_academic_classes_codes()))
        results.append(("学生搜索", self.test_academic_students_search()))
        
        # 体育功能测试
        results.append(("体育统计", self.test_sports_statistics()))
        
        # 错误处理测试
        results.append(("错误处理", self.test_error_handling()))
        
        # 文档访问测试
        results.append(("API文档", self.test_api_documentation()))
        
        # 输出测试结果
        print("\n" + "=" * 60)
        print("扩展测试结果汇总:")
        print("=" * 60)
        
        passed = 0
        failed = 0
        
        for test_name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name:<20} {status}")
            if result:
                passed += 1
            else:
                failed += 1
        
        print(f"\n总计: {len(results)} 个扩展测试")
        print(f"通过: {passed} 个")
        print(f"失败: {failed} 个")
        print(f"成功率: {(passed/len(results)*100):.1f}%")
        
        return failed == 0

def main():
    """主函数"""
    print("体育教学辅助系统 API v2 扩展测试工具")
    print("=" * 60)
    
    tester = APIv2ExtendedTester()
    success = tester.run_extended_tests()
    
    if success:
        print("\n🎉 所有扩展测试通过！API v2 功能完整。")
    else:
        print("\n⚠️  部分扩展测试失败，请检查相关功能。")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())