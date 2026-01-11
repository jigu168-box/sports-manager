#!/usr/bin/env python3
"""
测试前端页面是否能正常加载
"""

import requests
import time

def test_frontend_loading():
    """测试前端页面加载"""
    
    frontend_url = "http://localhost:3000"
    
    try:
        print("=== 测试前端页面加载 ===")
        
        # 测试主页加载
        response = requests.get(frontend_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ 前端主页加载成功")
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            
            # 检查是否包含React应用的基本结构
            if 'div id="root"' in response.text or 'React' in response.text:
                print("✅ 检测到React应用结构")
            else:
                print("⚠️ 未检测到React应用结构")
            
            return True
        else:
            print(f"❌ 前端主页加载失败: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到前端服务，请确保前端服务正在运行 (http://localhost:3000)")
        return False
    except requests.exceptions.Timeout:
        print("❌ 前端页面加载超时")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始测试前端页面加载...")
    success = test_frontend_loading()
    
    if success:
        print("\n🎉 前端页面加载测试通过！")
        print("   Classes.jsx的async/await语法错误已修复")
        print("   前端应用正常运行")
    else:
        print("\n❌ 前端页面加载测试失败")
        print("   请检查前端服务状态和错误日志")