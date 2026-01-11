#!/usr/bin/env python3
"""
测试前端浏览器显示
"""

import requests
import time

def test_frontend_access():
    """测试前端访问"""
    print("=== 测试前端访问 ===")
    
    try:
        # 测试前端是否可访问
        frontend_url = "http://localhost:5173"
        response = requests.get(frontend_url, timeout=5)
        
        if response.status_code == 200:
            print("✅ 前端服务正常运行")
            print(f"前端地址: {frontend_url}")
            print("请在浏览器中打开以下地址进行测试:")
            print(f"  主页: {frontend_url}")
            print(f"  班级管理: {frontend_url}/#/classes")
            print("\n请按以下步骤检查:")
            print("1. 打开浏览器开发者工具 (F12)")
            print("2. 切换到 Network 标签")
            print("3. 访问班级管理页面")
            print("4. 查看 /api/v1/classes/ 请求的响应数据")
            print("5. 检查年级字段是否为中文格式")
            
            # 检查前端是否正确代理API请求
            print("\n=== 检查前端API代理 ===")
            try:
                # 尝试通过前端代理访问API
                api_through_frontend = f"{frontend_url}/api/v1/classes/"
                response = requests.get(api_through_frontend, timeout=5)
                print(f"通过前端代理访问API: {response.status_code}")
            except:
                print("前端API代理可能未配置或不可用")
            
        else:
            print(f"❌ 前端服务访问失败: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到前端服务")
        print("请确保前端服务正在运行在 http://localhost:5173")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

def check_vite_config():
    """检查Vite配置"""
    print("\n=== 检查Vite配置 ===")
    
    try:
        with open('frontend/vite.config.js', 'r', encoding='utf-8') as f:
            config_content = f.read()
            print("Vite配置文件内容:")
            print(config_content)
            
            # 检查是否有API代理配置
            if 'proxy' in config_content:
                print("✅ 发现API代理配置")
            else:
                print("⚠️  未发现API代理配置")
                
    except FileNotFoundError:
        print("❌ 未找到 vite.config.js 文件")
    except Exception as e:
        print(f"❌ 读取配置文件失败: {str(e)}")

def provide_debugging_steps():
    """提供调试步骤"""
    print("\n=== 调试步骤建议 ===")
    print("如果用户仍然看到数字格式的年级，请按以下步骤排查:")
    print()
    print("1. 清除浏览器缓存:")
    print("   - 按 Ctrl+Shift+Delete")
    print("   - 选择清除缓存和Cookie")
    print("   - 或者使用无痕模式访问")
    print()
    print("2. 检查浏览器开发者工具:")
    print("   - 打开 F12 开发者工具")
    print("   - 切换到 Network 标签")
    print("   - 刷新班级管理页面")
    print("   - 查看 classes 请求的响应数据")
    print()
    print("3. 检查前端状态管理:")
    print("   - 在开发者工具 Console 中执行:")
    print("   - localStorage.clear()")
    print("   - sessionStorage.clear()")
    print("   - 然后刷新页面")
    print()
    print("4. 检查前端连接的后端地址:")
    print("   - 确认前端连接的是 http://localhost:8001")
    print("   - 检查 .env.development 文件中的配置")
    print()
    print("5. 如果问题仍然存在:")
    print("   - 可能是浏览器缓存了旧的JavaScript文件")
    print("   - 尝试硬刷新: Ctrl+F5")
    print("   - 或者重启前端开发服务器")

if __name__ == "__main__":
    test_frontend_access()
    check_vite_config()
    provide_debugging_steps()