#!/usr/bin/env python3
"""
测试前端令牌修复
"""

import requests
import json
from pathlib import Path

# 测试配置
BASE_URL = "http://localhost:8001"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

def test_complete_workflow():
    """测试完整的工作流程"""
    print("🧪 测试前端令牌修复")
    print("=" * 60)
    
    # 1. 登录获取令牌
    print("1. 登录获取令牌...")
    login_data = {
        "username": TEST_USERNAME,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code} - {response.text}")
        return
    
    data = response.json()
    token = data["access_token"]
    print(f"✅ 登录成功，令牌: {token[:30]}...")
    
    # 2. 测试学校信息API
    print("\n2. 测试学校信息API...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/school/info", headers=headers)
    if response.status_code == 200:
        print("✅ 学校信息获取成功")
    else:
        print(f"❌ 学校信息获取失败: {response.status_code} - {response.text}")
        return
    
    # 3. 创建测试图片
    print("\n3. 创建测试图片...")
    try:
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='red')
        test_image_path = Path("test_upload.png")
        img.save(test_image_path)
        print(f"✅ 创建测试图片: {test_image_path}")
    except ImportError:
        print("❌ PIL库未安装，跳过图片上传测试")
        return
    
    # 4. 测试图片上传
    print("\n4. 测试图片上传...")
    try:
        with open(test_image_path, 'rb') as f:
            files = {'file': (test_image_path.name, f, 'image/png')}
            params = {'upload_type': 'logo'}
            
            response = requests.post(
                f"{BASE_URL}/api/v1/upload/image", 
                headers=headers, 
                files=files, 
                params=params
            )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 图片上传成功: {result['url']}")
        else:
            print(f"❌ 图片上传失败: {response.status_code} - {response.text}")
        
        # 清理测试文件
        if test_image_path.exists():
            test_image_path.unlink()
            print(f"🧹 清理测试文件")
            
    except Exception as e:
        print(f"❌ 图片上传测试失败: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_complete_workflow()