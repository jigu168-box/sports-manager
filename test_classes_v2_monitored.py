#!/usr/bin/env python3
"""
V2 班级管理完整功能测试 - 带自我监控版本 (Windows兼容)
添加超时控制、进度监控和错误恢复机制
"""

import requests
import json
import sys
import time
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError

# 配置
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api/v2"
REQUEST_TIMEOUT = 10  # 单个请求超时时间（秒）
TEST_TIMEOUT = 300    # 总测试超时时间（秒）

class TestMonitor:
    """测试监控器"""
    def __init__(self):
        self.start_time = time.time()
        self.current_test = "初始化"
        self.test_count = 0
        self.success_count = 0
        self.error_count = 0
        self.is_running = True
        self.lock = threading.Lock()
        
    def update_test(self, test_name):
        """更新当前测试"""
        with self.lock:
            self.current_test = test_name
            self.test_count += 1
            elapsed = time.time() - self.start_time
            print(f"[{elapsed:.1f}s] 🧪 开始测试: {test_name}")
        
    def record_success(self):
        """记录成功"""
        with self.lock:
            self.success_count += 1
            elapsed = time.time() - self.start_time
            print(f"[{elapsed:.1f}s] ✅ 测试成功")
        
    def record_error(self, error):
        """记录错误"""
        with self.lock:
            self.error_count += 1
            elapsed = time.time() - self.start_time
            print(f"[{elapsed:.1f}s] ❌ 测试失败: {error}")
        
    def get_summary(self):
        """获取测试摘要"""
        with self.lock:
            elapsed = time.time() - self.start_time
            return {
                "total_time": elapsed,
                "total_tests": self.test_count,
                "success": self.success_count,
                "errors": self.error_count,
                "success_rate": (self.success_count / max(self.test_count, 1)) * 100
            }
        
    def stop(self):
        """停止监控"""
        self.is_running = False

# 全局监控器
monitor = TestMonitor()

def safe_request_with_timeout(method, url, timeout_seconds=REQUEST_TIMEOUT, **kwargs):
    """带超时的安全HTTP请求"""
    kwargs.setdefault('timeout', timeout_seconds)
    
    def make_request():
        if method.upper() == 'GET':
            return requests.get(url, **kwargs)
        elif method.upper() == 'POST':
            return requests.post(url, **kwargs)
        elif method.upper() == 'PUT':
            return requests.put(url, **kwargs)
        elif method.upper() == 'DELETE':
            return requests.delete(url, **kwargs)
    
    # 使用线程池执行请求，实现超时控制
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(make_request)
        try:
            return future.result(timeout=timeout_seconds + 5)
        except FutureTimeoutError:
            raise TimeoutError(f"请求超时 ({timeout_seconds + 5}秒)")

def safe_request(method, url, **kwargs):
    """安全的HTTP请求，带超时和重试"""
    for attempt in range(3):  # 最多重试3次
        try:
            return safe_request_with_timeout(method, url, **kwargs)
        except (requests.exceptions.RequestException, TimeoutError) as e:
            if attempt < 2:  # 不是最后一次尝试
                print(f"   重试 {attempt + 1}/3: {e}")
                time.sleep(1)
            else:
                raise e

def test_login():
    """测试登录获取token"""
    monitor.update_test("用户登录")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = safe_request('POST', f"{API_BASE}/auth/login", json=login_data)
        
        if response.status_code == 200:
            result = response.json()
            token = result.get('access_token')
            print(f"   获取到token: {token[:20]}...")
            monitor.record_success()
            return token
        else:
            monitor.record_error(f"登录失败: {response.status_code}")
            return None
            
    except Exception as e:
        monitor.record_error(f"登录异常: {e}")
        return None

def test_class_list(token):
    """测试获取班级列表"""
    monitor.update_test("获取班级列表")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = safe_request('GET', f"{API_BASE}/academic/classes/", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   总数: {result.get('total', 0)}, 当前页: {result.get('page', 1)}")
            monitor.record_success()
            return result
        else:
            monitor.record_error(f"获取列表失败: {response.status_code}")
            return None
            
    except Exception as e:
        monitor.record_error(f"获取列表异常: {e}")
        return None

def test_create_class(token):
    """测试创建班级"""
    monitor.update_test("创建班级")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 使用时间戳确保唯一性
    timestamp = int(time.time() % 10000)
    class_data = {
        "class_code": f"1101{timestamp % 10}",
        "class_name": f"测试班级{timestamp}",
        "grade": "1",
        "grade_level": 1,
        "academic_year": "2024-2025",
        "class_teacher_name": "张老师",
        "assistant_teacher_name": "李老师",
        "classroom": f"教学楼A{timestamp % 100 + 100}",
        "max_student_count": 50,
        "status": "active",
        "description": f"测试班级{timestamp}"
    }
    
    try:
        response = safe_request('POST', f"{API_BASE}/academic/classes/", json=class_data, headers=headers)
        
        if response.status_code == 201:
            result = response.json()
            print(f"   班级ID: {result.get('id')}, 编码: {result.get('class_code')}")
            monitor.record_success()
            return result
        else:
            monitor.record_error(f"创建失败: {response.status_code} - {response.text[:100]}")
            return None
            
    except Exception as e:
        monitor.record_error(f"创建异常: {e}")
        return None

def test_class_search(token):
    """测试班级搜索功能"""
    monitor.update_test("班级搜索")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    search_params = [
        {"grade": "1"},
        {"status": "active"}
    ]
    
    success_count = 0
    for params in search_params:
        try:
            response = safe_request('GET', f"{API_BASE}/academic/classes/", 
                                  params=params, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                print(f"   搜索 {params}: 找到 {result.get('total', 0)} 个班级")
                success_count += 1
            else:
                print(f"   搜索 {params}: 失败 {response.status_code}")
                
        except Exception as e:
            print(f"   搜索 {params}: 异常 {e}")
    
    if success_count > 0:
        monitor.record_success()
    else:
        monitor.record_error("所有搜索都失败")

def test_class_codes_api(token):
    """测试班级编码工具API"""
    monitor.update_test("班级编码工具")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 测试生成班级编码
        params = {
            "grade": "1",
            "campus": "主校区",
            "class_number": 3
        }
        response = safe_request('GET', f"{API_BASE}/academic/classes/codes/generate", 
                              params=params, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   生成编码: {result.get('code')}")
            
            # 测试解析班级编码
            class_code = result.get('code', '11013')
            response2 = safe_request('GET', f"{API_BASE}/academic/classes/codes/parse/{class_code}", 
                                   headers=headers)
            
            if response2.status_code == 200:
                result2 = response2.json()
                print(f"   解析编码: {result2.get('full_name')}")
                monitor.record_success()
            else:
                monitor.record_error(f"解析编码失败: {response2.status_code}")
        else:
            monitor.record_error(f"生成编码失败: {response.status_code}")
            
    except Exception as e:
        monitor.record_error(f"编码工具异常: {e}")

def test_class_export(token):
    """测试班级导出功能"""
    monitor.update_test("班级导出")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        # 只测试Excel导出，避免过长时间
        response = safe_request('GET', f"{API_BASE}/academic/classes/export", 
                              params={"format": "excel"}, 
                              headers=headers)
        
        if response.status_code == 200:
            print(f"   Excel导出成功: {len(response.content)} bytes")
            monitor.record_success()
        else:
            monitor.record_error(f"导出失败: {response.status_code}")
            
    except Exception as e:
        monitor.record_error(f"导出异常: {e}")

def test_delete_class(token, class_id):
    """测试删除班级"""
    if not class_id:
        return
        
    monitor.update_test(f"删除班级 (ID: {class_id})")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = safe_request('DELETE', f"{API_BASE}/academic/classes/{class_id}", headers=headers)
        
        if response.status_code == 200:
            print(f"   删除成功")
            monitor.record_success()
        else:
            monitor.record_error(f"删除失败: {response.status_code}")
            
    except Exception as e:
        monitor.record_error(f"删除异常: {e}")

def test_batch_delete_classes(token):
    """测试批量删除班级"""
    monitor.update_test("批量删除班级")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = safe_request('DELETE', f"{API_BASE}/academic/classes/deleteAll", headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   批量删除成功: {result.get('message')}")
            monitor.record_success()
        else:
            monitor.record_error(f"批量删除失败: {response.status_code}")
            
    except Exception as e:
        monitor.record_error(f"批量删除异常: {e}")

def monitor_thread():
    """监控线程，定期输出进度"""
    while monitor.is_running:
        time.sleep(30)  # 每30秒输出一次进度
        if monitor.is_running:
            summary = monitor.get_summary()
            print(f"\n📊 进度报告 [{summary['total_time']:.1f}s]: 当前测试={monitor.current_test}, "
                  f"完成={summary['total_tests']}, 成功={summary['success']}, "
                  f"失败={summary['errors']}\n")

def run_tests_with_timeout():
    """在超时控制下运行测试"""
    start_time = time.time()
    
    # 1. 登录获取token
    token = test_login()
    if not token:
        print("❌ 无法获取token，测试终止")
        return
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 2. 获取班级列表
    class_list = test_class_list(token)
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 3. 创建班级
    new_class = test_create_class(token)
    class_id = new_class.get('id') if new_class else None
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 4. 搜索功能测试
    test_class_search(token)
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 5. 班级编码工具测试
    test_class_codes_api(token)
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 6. 导出功能测试
    test_class_export(token)
    
    # 检查超时
    if time.time() - start_time > TEST_TIMEOUT:
        raise TimeoutError("测试总超时")
    
    # 7. 删除单个班级
    if class_id:
        test_delete_class(token, class_id)

def main():
    """主测试函数"""
    print("=" * 60)
    print("🧪 V2 班级管理完整功能测试 (监控版)")
    print("=" * 60)
    
    # 启动监控线程
    monitor_thread_obj = threading.Thread(target=monitor_thread, daemon=True)
    monitor_thread_obj.start()
    
    try:
        # 使用线程池执行测试，实现总超时控制
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(run_tests_with_timeout)
            try:
                future.result(timeout=TEST_TIMEOUT)
            except FutureTimeoutError:
                print(f"\n⏰ 测试总超时 ({TEST_TIMEOUT}秒)，强制结束")
            
    except KeyboardInterrupt:
        print(f"\n⚠️ 用户中断测试")
    except Exception as e:
        print(f"\n💥 测试异常: {e}")
    finally:
        monitor.stop()
        
        # 输出最终报告
        summary = monitor.get_summary()
        print("\n" + "=" * 60)
        print("📊 测试完成报告")
        print("=" * 60)
        print(f"总耗时: {summary['total_time']:.1f}秒")
        print(f"总测试: {summary['total_tests']}")
        print(f"成功: {summary['success']}")
        print(f"失败: {summary['errors']}")
        print(f"成功率: {summary['success_rate']:.1f}%")
        
        if summary['success_rate'] >= 80:
            print("🎉 测试整体成功！")
        elif summary['success_rate'] >= 60:
            print("⚠️ 测试部分成功，需要关注失败项")
        else:
            print("❌ 测试失败较多，需要检查系统状态")
        
        print("=" * 60)

if __name__ == "__main__":
    main()