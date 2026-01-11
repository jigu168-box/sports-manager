#!/usr/bin/env python3
"""
调试API响应
"""

import requests
import json

def debug_api_response():
    """调试API响应"""
    
    print("🔍 调试API响应...")
    
    try:
        response = requests.get('http://localhost:8001/api/v2/academic/classes/', timeout=10)
        
        print(f"📊 响应状态码: {response.status_code}")
        print(f"📊 响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"📊 数据类型: {type(data)}")
            
            if isinstance(data, dict):
                print(f"📊 字典键: {list(data.keys())}")
                
                # 检查是否有classes或items字段
                if 'classes' in data:
                    classes = data['classes']
                    print(f"📊 classes字段类型: {type(classes)}")
                    print(f"📊 classes长度: {len(classes) if isinstance(classes, list) else 'N/A'}")
                    
                    if isinstance(classes, list) and len(classes) > 0:
                        first_class = classes[0]
                        print(f"📊 第一个班级字段: {list(first_class.keys()) if isinstance(first_class, dict) else 'N/A'}")
                        
                        if isinstance(first_class, dict) and 'sports_teacher_name' in first_class:
                            print("✅ sports_teacher_name字段存在")
                            print(f"📊 字段值: {first_class['sports_teacher_name']}")
                        else:
                            print("❌ sports_teacher_name字段不存在")
                
                elif 'items' in data:
                    items = data['items']
                    print(f"📊 items字段类型: {type(items)}")
                    print(f"📊 items长度: {len(items) if isinstance(items, list) else 'N/A'}")
                
                # 显示完整响应
                print("\n📋 完整响应数据:")
                print(json.dumps(data, indent=2, ensure_ascii=False))
            
            elif isinstance(data, list):
                print(f"📊 数据长度: {len(data)}")
                
                if len(data) > 0:
                    first_item = data[0]
                    print(f"📊 第一项字段: {list(first_item.keys()) if isinstance(first_item, dict) else 'N/A'}")
                
                # 显示完整响应（前3项）
                print("\n📋 完整响应数据 (前3项):")
                for i, item in enumerate(data[:3]):
                    print(f"项目 {i+1}:")
                    print(json.dumps(item, indent=2, ensure_ascii=False))
                    print("-" * 40)
        
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"📊 响应内容: {response.text}")
    
    except Exception as e:
        print(f"❌ 调试失败: {e}")

if __name__ == "__main__":
    debug_api_response()