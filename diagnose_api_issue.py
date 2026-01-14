#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断API问题
"""
import sys
import os

print("=" * 80)
print("API问题诊断")
print("=" * 80)

# 1. 检查数据库数据
print("\n【步骤1】检查数据库数据")
print("-" * 80)
try:
    import sqlite3
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM national_standard_items")
    count = cursor.fetchone()[0]
    print(f"✓ 数据库中有 {count} 个测试项目")
    
    if count == 0:
        print("✗ 数据库为空！需要运行: python add_all_grades_complete.py")
    else:
        cursor.execute("SELECT grade, gender, COUNT(*) FROM national_standard_items GROUP BY grade, gender LIMIT 5")
        samples = cursor.fetchall()
        print("\n示例数据:")
        for grade, gender, cnt in samples:
            print(f"  - {grade} {gender}: {cnt}项")
    
    conn.close()
except Exception as e:
    print(f"✗ 数据库检查失败: {e}")

# 2. 检查后端模块
print("\n【步骤2】检查后端模块")
print("-" * 80)
sys.path.insert(0, 'sports-api')
try:
    from routes import national_standards
    print("✓ national_standards路由模块导入成功")
except Exception as e:
    print(f"✗ 路由模块导入失败: {e}")

# 3. 检查main.py中的路由注册
print("\n【步骤3】检查路由注册")
print("-" * 80)
try:
    with open('sports-api/main.py', 'r', encoding='utf-8') as f:
        content = f.read()
        if 'national_standards' in content:
            print("✓ main.py中包含national_standards")
            if 'app.include_router(national_standards.router' in content:
                print("✓ 路由已注册")
            else:
                print("✗ 路由未正确注册")
        else:
            print("✗ main.py中未找到national_standards")
except Exception as e:
    print(f"✗ 检查失败: {e}")

# 4. 测试API端点
print("\n【步骤4】测试API端点（需要后端运行）")
print("-" * 80)
print("请确保后端正在运行: python sports-api/main.py")
print("然后访问: http://localhost:8000/api/national-standards/items")
print("\n或者运行: python test_national_standards_api.py")

# 5. 检查前端配置
print("\n【步骤5】检查前端配置")
print("-" * 80)
try:
    with open('sports-web/src/components/PhysicalTest/TestItemConfig.jsx', 'r', encoding='utf-8') as f:
        content = f.read()
        if 'api.get' in content or 'axios.get' in content:
            print("✓ 前端包含API调用")
            if '/api/national-standards/items' in content:
                print("✓ API路径正确")
            else:
                print("✗ API路径可能不正确")
        else:
            print("✗ 前端未找到API调用")
except Exception as e:
    print(f"✗ 检查失败: {e}")

print("\n" + "=" * 80)
print("诊断完成")
print("=" * 80)
print("\n建议:")
print("1. 如果数据库为空，运行: python add_all_grades_complete.py")
print("2. 启动后端: cd sports-api && python main.py")
print("3. 启动前端: cd sports-web && npm start")
print("4. 打开浏览器控制台查看详细错误信息")
print("5. 使用 debug_api_test.html 测试API")
