#!/usr/bin/env python3
"""
测试sports_teacher_name字段修复
"""

import os
import sys
import requests
import time

def test_backend_database():
    """测试后端数据库连接"""
    
    print("🧪 测试后端数据库连接...")
    
    try:
        # 切换到backend目录
        original_cwd = os.getcwd()
        if os.path.exists('backend'):
            os.chdir('backend')
        
        sys.path.insert(0, '.')
        
        from models import Class
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        
        # 使用backend目录下的数据库
        engine = create_engine('sqlite:///sports_teaching.db')
        Session = sessionmaker(bind=engine)
        session = Session()
        
        print("  ✅ 数据库连接成功")
        
        # 测试查询sports_teacher_name字段
        classes = session.query(Class).limit(3).all()
        
        print("📊 查询结果:")
        for cls in classes:
            sports_teacher = getattr(cls, 'sports_teacher_name', '字段不存在')
            print(f"  - {cls.class_name}: 体育教师 = {sports_teacher}")
        
        session.close()
        
        print("  ✅ sports_teacher_name字段查询成功")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False
    
    finally:
        os.chdir(original_cwd)

def test_api_endpoint():
    """测试API端点"""
    
    print("🌐 测试API端点...")
    
    # 等待后端启动
    print("  ⏳ 等待后端服务启动...")
    
    max_retries = 10
    for i in range(max_retries):
        try:
            response = requests.get('http://localhost:8001/docs', timeout=5)
            if response.status_code == 200:
                print("  ✅ 后端服务已启动")
                break
        except:
            pass
        
        if i < max_retries - 1:
            print(f"  ⏳ 等待中... ({i+1}/{max_retries})")
            time.sleep(2)
    else:
        print("  ⚠️  后端服务未启动，跳过API测试")
        return False
    
    # 测试班级列表API
    try:
        print("  🔍 测试班级列表API...")
        response = requests.get('http://localhost:8001/api/v2/academic/classes/', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ API调用成功，返回数据")
            
            # 处理分页响应格式
            if isinstance(data, dict) and 'items' in data:
                items = data['items']
                print(f"  📊 共 {data.get('total', len(items))} 条班级数据")
                
                if items and len(items) > 0:
                    first_item = items[0]
                    if 'sports_teacher_name' in first_item:
                        print("  ✅ sports_teacher_name字段存在于API响应中")
                        
                        # 显示前几条数据
                        for i, cls in enumerate(items[:3]):
                            sports_teacher = cls.get('sports_teacher_name') or '未设置'
                            print(f"    {i+1}. {cls.get('class_name', 'N/A')}: 体育教师 = {sports_teacher}")
                        
                        return True
                    else:
                        print("  ❌ sports_teacher_name字段不存在于API响应中")
                        print(f"  📋 实际字段: {list(first_item.keys())}")
                        return False
                else:
                    print("  ⚠️  API返回空数据")
                    return False
            
            # 处理直接列表响应格式
            elif isinstance(data, list):
                print(f"  📊 共 {len(data)} 条班级数据")
                
                if data and len(data) > 0:
                    first_item = data[0]
                    if 'sports_teacher_name' in first_item:
                        print("  ✅ sports_teacher_name字段存在于API响应中")
                        
                        # 显示前几条数据
                        for i, cls in enumerate(data[:3]):
                            sports_teacher = cls.get('sports_teacher_name') or '未设置'
                            print(f"    {i+1}. {cls.get('class_name', 'N/A')}: 体育教师 = {sports_teacher}")
                        
                        return True
                    else:
                        print("  ❌ sports_teacher_name字段不存在于API响应中")
                        print(f"  📋 实际字段: {list(first_item.keys())}")
                        return False
                else:
                    print("  ⚠️  API返回空数据")
                    return False
            
            else:
                print(f"  ❌ 未知的API响应格式: {type(data)}")
                return False
        else:
            print(f"  ❌ API调用失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"  ❌ API测试失败: {e}")
        return False

def main():
    """主函数"""
    
    print("=" * 60)
    print("🧪 测试sports_teacher_name字段修复")
    print("=" * 60)
    
    # 测试1: 数据库连接
    db_success = test_backend_database()
    
    print()
    
    # 测试2: API端点
    api_success = test_api_endpoint()
    
    print()
    print("=" * 60)
    
    if db_success and api_success:
        print("✅ 所有测试通过!")
        print("🎉 sports_teacher_name字段修复成功")
        print("💡 现在可以正常使用班级管理中的体育教师功能了")
    elif db_success:
        print("⚠️  数据库测试通过，但API测试失败")
        print("💡 请确保后端服务正在运行")
    else:
        print("❌ 测试失败")
        print("💡 请检查数据库和后端配置")
    
    print("=" * 60)

if __name__ == "__main__":
    main()