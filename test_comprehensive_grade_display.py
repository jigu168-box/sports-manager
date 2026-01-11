#!/usr/bin/env python3
"""
综合测试年级显示问题
"""

import requests
import json
import time

def test_comprehensive_grade_display():
    """综合测试年级显示"""
    print("=== 综合测试年级显示问题 ===")
    
    try:
        # 1. 登录获取token
        login_url = "http://localhost:8001/api/v1/auth/login"
        login_data = {
            "username": "admin_user",
            "password": "admin123"
        }
        
        response = requests.post(login_url, json=login_data)
        if response.status_code != 200:
            print(f"❌ 登录失败: {response.status_code}")
            return
        
        token = response.json().get("access_token")
        print("✅ 登录成功")
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        # 2. 测试班级列表API
        print("\n=== 测试班级列表API ===")
        classes_url = "http://localhost:8001/api/v1/classes/"
        response = requests.get(classes_url, headers=headers)
        
        if response.status_code != 200:
            print(f"❌ 获取班级列表失败: {response.status_code}")
            return
        
        result = response.json()
        classes = result.get('items', [])
        
        print(f"📊 API返回 {len(classes)} 个班级")
        
        # 检查年级格式
        grade_analysis = {}
        for cls in classes:
            grade = cls.get('grade', '')
            if grade not in grade_analysis:
                grade_analysis[grade] = 0
            grade_analysis[grade] += 1
        
        print("\n年级分布:")
        for grade, count in sorted(grade_analysis.items()):
            is_numeric = grade.isdigit() or grade in ["11", "12", "13", "14", "15", "16"]
            status = "⚠️ 数字格式" if is_numeric else "✅ 中文格式"
            print(f"  {grade:10s}: {count:2d} 个班级 {status}")
        
        # 3. 测试智能导入后的班级
        print("\n=== 检查智能导入的班级 ===")
        imported_classes = [cls for cls in classes if cls.get('className', '').isdigit() and len(cls.get('className', '')) == 5]
        
        if imported_classes:
            print(f"发现 {len(imported_classes)} 个智能导入的班级:")
            print("ID | 年级 | 班级编码 | 学生人数")
            print("-" * 40)
            for cls in imported_classes[:10]:
                print(f"{cls['id']:2d} | {cls['grade']:6s} | {cls['className']:8s} | {cls['currentStudentCount']:4d}")
        else:
            print("没有发现智能导入的班级")
        
        # 4. 模拟前端数据处理
        print("\n=== 模拟前端数据处理 ===")
        
        # 检查前端是否会收到正确的数据
        sample_classes = classes[:5]
        print("前端将收到的数据样本:")
        for cls in sample_classes:
            print(f"  班级ID: {cls['id']}")
            print(f"  年级: '{cls['grade']}'")
            print(f"  班级名称: '{cls['className']}'")
            print(f"  班主任: '{cls['coach']}'")
            print("  ---")
        
        # 5. 检查是否有缓存问题
        print("\n=== 检查可能的缓存问题 ===")
        
        # 多次请求检查一致性
        for i in range(3):
            response = requests.get(classes_url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                first_class = data.get('items', [{}])[0]
                grade = first_class.get('grade', '')
                print(f"请求 {i+1}: 第一个班级年级 = '{grade}'")
            time.sleep(0.5)
        
        # 6. 生成前端调试建议
        print("\n=== 前端调试建议 ===")
        print("1. 检查浏览器开发者工具的Network标签")
        print("2. 查看 /api/v1/classes/ 请求的响应数据")
        print("3. 检查前端是否有本地缓存或状态管理问题")
        print("4. 确认前端连接的是正确的后端端口 (8001)")
        print("5. 清除浏览器缓存并刷新页面")
        
        # 7. 检查前端配置
        print("\n=== 检查前端配置 ===")
        try:
            with open('frontend/.env.development', 'r', encoding='utf-8') as f:
                env_content = f.read()
                print("前端环境配置:")
                print(env_content)
        except:
            print("无法读取前端环境配置文件")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_comprehensive_grade_display()