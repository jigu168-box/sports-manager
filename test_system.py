#!/usr/bin/env python3
"""
体育教学辅助系统 - 系统测试脚本
用于验证系统各组件是否正常工作
"""

import sys
import os
from pathlib import Path

# 添加backend目录到Python路径
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        # 测试基础依赖
        import fastapi
        import sqlalchemy
        import pydantic
        print("✅ 基础依赖包导入成功")
        
        # 测试项目模块
        from config import settings
        print(f"✅ 配置模块导入成功 - 环境: {settings.environment}")
        
        from database import Base, engine
        print("✅ 数据库模块导入成功")
        
        from models import User, Student, Class
        print("✅ 数据模型导入成功")
        
        from auth import AuthService
        print("✅ 认证模块导入成功")
        
        return True
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_database():
    """测试数据库连接"""
    print("\n🔍 测试数据库连接...")
    
    try:
        from database import engine, Base
        from sqlalchemy import text
        
        # 测试数据库连接
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ 数据库连接成功")
            
        # 创建表结构
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库表创建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

def test_auth():
    """测试认证系统"""
    print("\n🔍 测试认证系统...")
    
    try:
        from auth import AuthService
        
        # 测试密码加密
        password = "test123"
        hashed = AuthService.get_password_hash(password)
        print("✅ 密码加密成功")
        
        # 测试密码验证
        is_valid = AuthService.verify_password(password, hashed)
        if is_valid:
            print("✅ 密码验证成功")
        else:
            print("❌ 密码验证失败")
            return False
        
        # 测试JWT令牌
        token_data = {"sub": "1", "username": "test"}
        token = AuthService.create_access_token(token_data)
        print("✅ JWT令牌创建成功")
        
        # 验证令牌
        payload = AuthService.verify_token(token)
        if payload and payload.get("sub") == "1":
            print("✅ JWT令牌验证成功")
        else:
            print("❌ JWT令牌验证失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 认证系统测试失败: {e}")
        return False

def test_crud():
    """测试CRUD操作"""
    print("\n🔍 测试CRUD操作...")
    
    try:
        from database import SessionLocal
        from crud import user_crud
        from schemas import UserCreate
        from models import User
        
        db = SessionLocal()
        
        try:
            # 测试用户创建
            test_user_data = UserCreate(
                username="test_user",
                email="test@example.com",
                real_name="测试用户",
                password="test123",
                role="student"
            )
            
            # 检查用户是否已存在
            existing_user = user_crud.get_user_by_username(db, "test_user")
            if existing_user:
                print("✅ 测试用户已存在，跳过创建")
            else:
                user = user_crud.create_user(db, test_user_data)
                print("✅ 用户创建成功")
            
            # 测试用户查询
            user = user_crud.get_user_by_username(db, "test_user")
            if user:
                print("✅ 用户查询成功")
            else:
                print("❌ 用户查询失败")
                return False
            
            return True
            
        finally:
            db.close()
        
    except Exception as e:
        print(f"❌ CRUD操作测试失败: {e}")
        return False

def test_api():
    """测试API服务器"""
    print("\n🔍 测试API服务器...")
    
    try:
        from simple_fastapi import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # 测试健康检查
        response = client.get("/health")
        if response.status_code == 200:
            print("✅ 健康检查API正常")
        else:
            print(f"❌ 健康检查API失败: {response.status_code}")
            return False
        
        # 测试根路径
        response = client.get("/")
        if response.status_code == 200:
            print("✅ 根路径API正常")
        else:
            print(f"❌ 根路径API失败: {response.status_code}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ API服务器测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("🏫 体育教学辅助系统 - 系统测试")
    print("=" * 60)
    
    tests = [
        ("模块导入", test_imports),
        ("数据库连接", test_database),
        ("认证系统", test_auth),
        ("CRUD操作", test_crud),
        ("API服务器", test_api)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统准备就绪。")
        print("\n📋 下一步操作:")
        print("1. 运行数据库初始化: python backend/init_db.py")
        print("2. 启动后端服务: python backend/simple_fastapi.py")
        print("3. 启动前端服务: npm run dev (在frontend目录)")
        return True
    else:
        print("❌ 部分测试失败，请检查错误信息。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)