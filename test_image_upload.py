#!/usr/bin/env python3
"""
测试图片上传功能
"""

import requests
import json
from pathlib import Path

# 测试配置
BASE_URL = "http://localhost:8001"
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"

def test_login():
    """测试登录获取token"""
    login_data = {
        "username": TEST_USERNAME,
        "password": TEST_PASSWORD
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ 登录成功")
        return data["access_token"]
    else:
        print(f"❌ 登录失败: {response.status_code} - {response.text}")
        return None

def test_school_info_get(token):
    """测试获取学校信息"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/school/info", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ 获取学校信息成功")
        print(f"学校名称: {data.get('schoolName', '未设置')}")
        return data
    else:
        print(f"❌ 获取学校信息失败: {response.status_code} - {response.text}")
        return None

def test_school_info_update(token):
    """测试更新学校信息"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    update_data = {
        "schoolName": "测试小学",
        "schoolLevel": "primary",
        "principal": "测试校长",
        "establishedYear": 2000,
        "phone": "010-12345678",
        "email": "test@school.com",
        "address": "测试地址123号",
        "description": "这是一个测试学校",
        "totalStudents": 500,
        "totalTeachers": 50,
        "campusArea": "10000",
        "buildingArea": "5000"
    }
    
    response = requests.put(f"{BASE_URL}/api/v1/school/info", headers=headers, json=update_data)
    
    if response.status_code == 200:
        print("✅ 更新学校信息成功")
        return True
    else:
        print(f"❌ 更新学校信息失败: {response.status_code} - {response.text}")
        return False

def create_test_image():
    """创建一个测试图片文件"""
    try:
        from PIL import Image
        
        # 创建一个简单的测试图片
        img = Image.new('RGB', (200, 200), color='blue')
        test_image_path = Path("test_logo.png")
        img.save(test_image_path)
        print(f"✅ 创建测试图片: {test_image_path}")
        return test_image_path
    except ImportError:
        print("❌ PIL库未安装，无法创建测试图片")
        return None

def test_image_upload(token, image_path, upload_type="logo"):
    """测试图片上传"""
    if not image_path or not image_path.exists():
        print("❌ 测试图片不存在")
        return None
    
    headers = {"Authorization": f"Bearer {token}"}
    
    with open(image_path, 'rb') as f:
        files = {'file': (image_path.name, f, 'image/png')}
        params = {'upload_type': upload_type}
        
        response = requests.post(
            f"{BASE_URL}/api/v1/upload/image", 
            headers=headers, 
            files=files, 
            params=params
        )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 图片上传成功: {data['url']}")
        return data['url']
    else:
        print(f"❌ 图片上传失败: {response.status_code} - {response.text}")
        return None

def main():
    print("=" * 50)
    print("🧪 测试图片上传功能")
    print("=" * 50)
    
    # 1. 测试登录
    print("\n1. 测试登录...")
    token = test_login()
    if not token:
        return
    
    # 2. 测试获取学校信息
    print("\n2. 测试获取学校信息...")
    school_info = test_school_info_get(token)
    
    # 3. 测试更新学校信息
    print("\n3. 测试更新学校信息...")
    test_school_info_update(token)
    
    # 4. 创建测试图片
    print("\n4. 创建测试图片...")
    test_image = create_test_image()
    
    # 5. 测试图片上传
    if test_image:
        print("\n5. 测试图片上传...")
        logo_url = test_image_upload(token, test_image, "logo")
        
        if logo_url:
            # 6. 测试更新学校信息包含图片URL
            print("\n6. 测试保存图片URL到学校信息...")
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            update_data = {
                "schoolName": "测试小学（带校徽）",
                "logoUrl": logo_url
            }
            
            response = requests.put(f"{BASE_URL}/api/v1/school/info", headers=headers, json=update_data)
            
            if response.status_code == 200:
                print("✅ 保存图片URL成功")
            else:
                print(f"❌ 保存图片URL失败: {response.status_code} - {response.text}")
        
        # 清理测试文件
        if test_image.exists():
            test_image.unlink()
            print(f"🧹 清理测试文件: {test_image}")
    
    print("\n" + "=" * 50)
    print("🎉 测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()