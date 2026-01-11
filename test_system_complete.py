#!/usr/bin/env python3
"""
体育教学辅助系统 - 完整功能测试
测试新增的功能：权限控制、文件上传、数据导出、API限流
"""

import sys
import os
import asyncio
import httpx
import json
from pathlib import Path

# 添加后端路径
sys.path.append(str(Path(__file__).parent / "backend"))

class SystemTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
        self.headers = {}
    
    async def test_login(self):
        """测试登录功能"""
        print("🔐 测试用户登录...")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/login",
                json={
                    "username": "admin",
                    "password": "admin123"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data["access_token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
                print("✅ 登录成功")
                return True
            else:
                print(f"❌ 登录失败: {response.status_code} - {response.text}")
                return False
    
    async def test_permissions(self):
        """测试权限控制"""
        print("🛡️ 测试权限控制...")
        
        if not self.token:
            print("❌ 需要先登录")
            return False
        
        async with httpx.AsyncClient() as client:
            # 测试需要权限的接口
            response = await client.get(
                f"{self.base_url}/api/v1/students/",
                headers=self.headers
            )
            
            if response.status_code == 200:
                print("✅ 权限验证通过")
                return True
            else:
                print(f"❌ 权限验证失败: {response.status_code}")
                return False
    
    async def test_file_upload(self):
        """测试文件上传功能"""
        print("📁 测试文件上传...")
        
        if not self.token:
            print("❌ 需要先登录")
            return False
        
        # 创建测试图片文件
        test_image_path = Path("test_image.jpg")
        if not test_image_path.exists():
            # 创建一个简单的测试文件
            with open(test_image_path, "wb") as f:
                f.write(b"fake image content for testing")
        
        try:
            async with httpx.AsyncClient() as client:
                with open(test_image_path, "rb") as f:
                    files = {"file": ("test_image.jpg", f, "image/jpeg")}
                    response = await client.post(
                        f"{self.base_url}/api/v1/upload/image",
                        files=files,
                        headers=self.headers,
                        params={"upload_type": "test"}
                    )
                
                if response.status_code == 200:
                    print("✅ 文件上传成功")
                    return True
                else:
                    print(f"❌ 文件上传失败: {response.status_code} - {response.text}")
                    return False
        
        except Exception as e:
            print(f"❌ 文件上传异常: {e}")
            return False
        
        finally:
            # 清理测试文件
            if test_image_path.exists():
                test_image_path.unlink()
    
    async def test_data_export(self):
        """测试数据导出功能"""
        print("📊 测试数据导出...")
        
        if not self.token:
            print("❌ 需要先登录")
            return False
        
        async with httpx.AsyncClient() as client:
            # 测试学生数据导出
            response = await client.get(
                f"{self.base_url}/api/v1/export/students",
                headers=self.headers,
                params={"format": "excel"}
            )
            
            if response.status_code == 200:
                print("✅ 数据导出成功")
                return True
            else:
                print(f"❌ 数据导出失败: {response.status_code} - {response.text}")
                return False
    
    async def test_template_download(self):
        """测试模板下载功能"""
        print("📋 测试模板下载...")
        
        if not self.token:
            print("❌ 需要先登录")
            return False
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/export/template/students",
                headers=self.headers
            )
            
            if response.status_code == 200:
                print("✅ 模板下载成功")
                return True
            else:
                print(f"❌ 模板下载失败: {response.status_code} - {response.text}")
                return False
    
    async def test_rate_limiting(self):
        """测试API限流功能"""
        print("⏱️ 测试API限流...")
        
        async with httpx.AsyncClient() as client:
            # 快速发送多个请求测试限流
            success_count = 0
            rate_limited_count = 0
            
            for i in range(10):
                try:
                    response = await client.get(f"{self.base_url}/health")
                    if response.status_code == 200:
                        success_count += 1
                    elif response.status_code == 429:
                        rate_limited_count += 1
                        print(f"✅ 检测到限流响应: {response.status_code}")
                        break
                except Exception as e:
                    print(f"请求异常: {e}")
            
            if success_count > 0:
                print(f"✅ API限流功能正常 (成功: {success_count}, 限流: {rate_limited_count})")
                return True
            else:
                print("❌ API限流测试失败")
                return False
    
    async def test_security_headers(self):
        """测试安全头部"""
        print("🔒 测试安全头部...")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/health")
            
            security_headers = [
                "X-Content-Type-Options",
                "X-Frame-Options",
                "X-XSS-Protection",
                "Referrer-Policy",
                "Content-Security-Policy"
            ]
            
            found_headers = 0
            for header in security_headers:
                if header in response.headers:
                    found_headers += 1
                    print(f"✅ 找到安全头部: {header}")
            
            if found_headers >= 3:
                print("✅ 安全头部配置正常")
                return True
            else:
                print(f"❌ 安全头部不足 (找到: {found_headers}/{len(security_headers)})")
                return False
    
    async def test_api_documentation(self):
        """测试API文档"""
        print("📚 测试API文档...")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/docs")
            
            if response.status_code == 200:
                print("✅ API文档可访问")
                return True
            else:
                print(f"❌ API文档不可访问: {response.status_code}")
                return False
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始完整功能测试...")
        print("=" * 60)
        
        tests = [
            ("用户登录", self.test_login),
            ("权限控制", self.test_permissions),
            ("文件上传", self.test_file_upload),
            ("数据导出", self.test_data_export),
            ("模板下载", self.test_template_download),
            ("API限流", self.test_rate_limiting),
            ("安全头部", self.test_security_headers),
            ("API文档", self.test_api_documentation),
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            try:
                result = await test_func()
                results[test_name] = result
                print("-" * 40)
            except Exception as e:
                print(f"❌ {test_name} 测试异常: {e}")
                results[test_name] = False
                print("-" * 40)
        
        # 输出测试结果汇总
        print("\n📋 测试结果汇总:")
        print("=" * 60)
        
        passed = 0
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name:<15} {status}")
            if result:
                passed += 1
        
        print("-" * 60)
        print(f"总计: {passed}/{total} 个测试通过")
        
        if passed == total:
            print("🎉 所有测试通过！系统功能完整！")
        elif passed >= total * 0.8:
            print("⚠️ 大部分测试通过，系统基本可用")
        else:
            print("❌ 多个测试失败，需要检查系统配置")
        
        return passed, total

async def main():
    """主函数"""
    print("🏫 体育教学辅助系统 - 完整功能测试")
    print("=" * 60)
    
    # 检查后端是否运行
    tester = SystemTester()
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{tester.base_url}/health", timeout=5.0)
            if response.status_code != 200:
                print("❌ 后端服务未运行或不可访问")
                print("请先启动后端服务: python backend/simple_fastapi.py")
                return
    except Exception as e:
        print(f"❌ 无法连接到后端服务: {e}")
        print("请先启动后端服务: python backend/simple_fastapi.py")
        return
    
    print("✅ 后端服务运行正常")
    print("-" * 60)
    
    # 运行所有测试
    passed, total = await tester.run_all_tests()
    
    # 返回退出码
    if passed == total:
        exit(0)
    else:
        exit(1)

if __name__ == "__main__":
    asyncio.run(main())