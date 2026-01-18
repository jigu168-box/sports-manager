#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统状态实时监控
"""

import requests
import time
import json
from datetime import datetime

def check_system_status():
    """检查系统状态"""
    status = {
        "timestamp": datetime.now().isoformat(),
        "sports-web": {"status": "unknown", "url": "http://localhost:5173"},
        "sports-api": {"status": "unknown", "url": "http://localhost:8001"},
        "api_v2": {"status": "unknown", "endpoints": {}},
        "overall": "unknown"
    }
    
    # 检查前端
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        if response.status_code == 200:
            status["sports-web"]["status"] = "healthy"
            status["sports-web"]["response_time"] = response.elapsed.total_seconds()
        else:
            status["sports-web"]["status"] = "error"
            status["sports-web"]["error"] = f"HTTP {response.status_code}"
    except Exception as e:
        status["sports-web"]["status"] = "error"
        status["sports-web"]["error"] = str(e)
    
    # 检查后端
    try:
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            status["sports-api"]["status"] = "healthy"
            status["sports-api"]["response_time"] = response.elapsed.total_seconds()
            status["sports-api"]["data"] = response.json()
        else:
            status["sports-api"]["status"] = "error"
            status["sports-api"]["error"] = f"HTTP {response.status_code}"
    except Exception as e:
        status["sports-api"]["status"] = "error"
        status["sports-api"]["error"] = str(e)
    
    # 检查V2 API
    if status["sports-api"]["status"] == "healthy":
        try:
            # 登录获取token
            login_response = requests.post(
                "http://localhost:8001/api/v2/auth/login",
                json={"username": "admin", "password": "admin123"},
                timeout=5
            )
            
            if login_response.status_code == 200:
                token = login_response.json().get("access_token")
                headers = {"Authorization": f"Bearer {token}"}
                
                # 测试关键API端点
                endpoints = {
                    "auth": "/api/v2/auth/me",
                    "system": "/api/v2/admin/system/info",
                    "users": "/api/v2/admin/users/",
                    "students": "/api/v2/academic/students/",
                    "classes": "/api/v2/academic/classes/"
                }
                
                healthy_count = 0
                for name, endpoint in endpoints.items():
                    try:
                        response = requests.get(
                            f"http://localhost:8001{endpoint}",
                            headers=headers,
                            timeout=3
                        )
                        
                        if response.status_code == 200:
                            status["api_v2"]["endpoints"][name] = {
                                "status": "healthy",
                                "response_time": response.elapsed.total_seconds()
                            }
                            healthy_count += 1
                        else:
                            status["api_v2"]["endpoints"][name] = {
                                "status": "error",
                                "error": f"HTTP {response.status_code}"
                            }
                    except Exception as e:
                        status["api_v2"]["endpoints"][name] = {
                            "status": "error",
                            "error": str(e)
                        }
                
                if healthy_count == len(endpoints):
                    status["api_v2"]["status"] = "healthy"
                elif healthy_count > 0:
                    status["api_v2"]["status"] = "partial"
                else:
                    status["api_v2"]["status"] = "error"
                    
            else:
                status["api_v2"]["status"] = "error"
                status["api_v2"]["error"] = "Authentication failed"
                
        except Exception as e:
            status["api_v2"]["status"] = "error"
            status["api_v2"]["error"] = str(e)
    
    # 计算总体状态
    if (status["sports-web"]["status"] == "healthy" and 
        status["sports-api"]["status"] == "healthy" and 
        status["api_v2"]["status"] == "healthy"):
        status["overall"] = "healthy"
    elif (status["sports-web"]["status"] in ["healthy", "partial"] and 
          status["sports-api"]["status"] in ["healthy", "partial"]):
        status["overall"] = "partial"
    else:
        status["overall"] = "error"
    
    return status

def display_status(status):
    """显示状态"""
    print(f"\n🕐 {status['timestamp']}")
    print("=" * 60)
    
    # 前端状态
    frontend_icon = {"healthy": "✅", "partial": "⚠️", "error": "❌", "unknown": "❓"}
    print(f"🌐 前端服务: {frontend_icon.get(status['sports-web']['status'], '❓')} {status['sports-web']['status']}")
    if "response_time" in status["sports-web"]:
        print(f"   响应时间: {status['sports-web']['response_time']:.3f}s")
    if "error" in status["sports-web"]:
        print(f"   错误: {status['sports-web']['error']}")
    
    # 后端状态
    backend_icon = {"healthy": "✅", "partial": "⚠️", "error": "❌", "unknown": "❓"}
    print(f"🔧 后端服务: {backend_icon.get(status['sports-api']['status'], '❓')} {status['sports-api']['status']}")
    if "response_time" in status["sports-api"]:
        print(f"   响应时间: {status['sports-api']['response_time']:.3f}s")
    if "data" in status["sports-api"]:
        print(f"   版本: {status['sports-api']['data'].get('version', 'Unknown')}")
    if "error" in status["sports-api"]:
        print(f"   错误: {status['sports-api']['error']}")
    
    # V2 API状态
    api_icon = {"healthy": "✅", "partial": "⚠️", "error": "❌", "unknown": "❓"}
    print(f"🚀 V2 API: {api_icon.get(status['api_v2']['status'], '❓')} {status['api_v2']['status']}")
    
    if "endpoints" in status["api_v2"]:
        for name, endpoint_status in status["api_v2"]["endpoints"].items():
            endpoint_icon = {"healthy": "✅", "partial": "⚠️", "error": "❌"}
            print(f"   {name}: {endpoint_icon.get(endpoint_status['status'], '❓')}", end="")
            if "response_time" in endpoint_status:
                print(f" ({endpoint_status['response_time']:.3f}s)")
            elif "error" in endpoint_status:
                print(f" - {endpoint_status['error']}")
            else:
                print()
    
    if "error" in status["api_v2"]:
        print(f"   错误: {status['api_v2']['error']}")
    
    # 总体状态
    overall_icon = {"healthy": "🟢", "partial": "🟡", "error": "🔴", "unknown": "⚪"}
    print(f"\n📊 总体状态: {overall_icon.get(status['overall'], '⚪')} {status['overall'].upper()}")

def main():
    """主函数"""
    print("🔍 系统状态实时监控")
    print("按 Ctrl+C 停止监控")
    print("=" * 60)
    
    try:
        while True:
            status = check_system_status()
            
            # 清屏（Windows）
            import os
            if os.name == 'nt':
                os.system('cls')
            else:
                os.system('clear')
            
            print("🔍 系统状态实时监控")
            print("按 Ctrl+C 停止监控")
            display_status(status)
            
            # 保存状态到文件
            with open("system_status.json", "w", encoding="utf-8") as f:
                json.dump(status, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 状态已保存到: system_status.json")
            print("⏱️  30秒后刷新...")
            
            time.sleep(30)
            
    except KeyboardInterrupt:
        print("\n\n👋 监控已停止")

if __name__ == "__main__":
    main()