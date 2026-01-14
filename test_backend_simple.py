#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试后端API
"""
import sys
import os

# 添加sports-api到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'sports-api'))

print("=" * 80)
print("测试后端模块导入")
print("=" * 80)

try:
    print("\n1. 测试导入database模块...")
    from database import get_db, engine
    print("   ✓ database模块导入成功")
except Exception as e:
    print(f"   ✗ database模块导入失败: {e}")
    sys.exit(1)

try:
    print("\n2. 测试导入models_national_standards模块...")
    from models_national_standards import NationalStandardVersion, NationalStandardItem
    print("   ✓ models_national_standards模块导入成功")
except Exception as e:
    print(f"   ✗ models_national_standards模块导入失败: {e}")
    sys.exit(1)

try:
    print("\n3. 测试导入national_standards路由...")
    from routes import national_standards
    print("   ✓ national_standards路由导入成功")
except Exception as e:
    print(f"   ✗ national_standards路由导入失败: {e}")
    print(f"   尝试直接导入...")
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'sports-api', 'routes'))
        import national_standards
        print("   ✓ 直接导入成功")
    except Exception as e2:
        print(f"   ✗ 直接导入也失败: {e2}")
        sys.exit(1)

try:
    print("\n4. 测试数据库连接...")
    from sqlalchemy import text
    db = next(get_db())
    db.execute(text("SELECT 1"))
    print("   ✓ 数据库连接成功")
    
    print("\n5. 测试查询测试项目...")
    items = db.query(NationalStandardItem).limit(5).all()
    print(f"   ✓ 查询成功，找到 {len(items)} 个测试项目")
    if items:
        print(f"   示例: {items[0].item_name} ({items[0].grade} {items[0].gender})")
    
    db.close()
except Exception as e:
    print(f"   ✗ 数据库操作失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("所有测试通过！后端模块正常")
print("=" * 80)
